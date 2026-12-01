import os # Importă modulul de bază al sistemului de operare, folosit aici pentru manipularea căilor de fișiere/foldere (path).
from sklearn.model_selection import KFold # Importă funcția de partiționare a datelor în 5 grupuri distincte (Cross-Validation) pentru evaluarea echitabilă a modelului.
import pandas as pd # Importă biblioteca pandas pentru citirea, manipularea și căutarea în fișierele .csv (tabele de date).
import torch # Importă framework-ul PyTorch de bază, obligatoriu pentru orice manipulare de tensori și instanțiere a dispozitivelor de calcul (GPU/CPU).
import torch.nn as nn # Importă arhitecturile rețelelor neurale, oferind acces la straturi precum Conv1d, Conv2d, Linear, GRU etc.
import torch.nn.functional as F # Oferă acces direct la funcții deterministe (care nu au parametri ce se învață) precum funcțiile de loss (BCE, Huber) sau activare (GELU).
import torch.optim as optim # Importă pachetul de algoritmi de optimizare, necesar pentru instanțierea optimizatorului AdamW și a scheduler-ului de learning rate.
from torch.utils.data import Dataset, DataLoader # Importă clasele esențiale pentru crearea unui tipar de citire al datelor și împărțirea automată a acestora în loturi de antrenament (batch-uri).
import numpy as np # Importă numpy pentru operații matematice de nivel jos, necesare pentru mixup, augmentări vectoriale sau array-uri generale.
import cv2 # Importă biblioteca OpenCV pentru citirea rapidă și redimensionarea imaginilor radio (spectrograme) direct de pe disc.
import time # Importă modulul pentru manipularea timpului de sistem (deși în scriptul curent pare a fi doar importat fără a fi folosit activ).

""" # Începutul blocului de comentariu multilinie nativ care explică viziunea generală a arhitecturii V8Net (DeepPulse RNN).
V8 Architecture Implementation: Multi-Scale CNN-RNN Hybrid for Signal counting # Titlul descrierii arhitecturii: model hibrid pentru numărarea de semnale.
This pipeline utilizes learnable signal pre-processing, sequential modeling via Bi-GRU, # Oferă contextul principal: pre-procesare învățabilă, secvențiere Bi-GRU.
and Stochastic Weight Averaging (SWA) to maximize generalization in noisy radio spectrograms # Explică rolul SWA de a asigura generalizarea pe spectrograme bruiate.
""" # Finalul blocului de comentariu descriptiv original al autorului.

# ResNeXt-style block with Instance Normalization # Comentariu original: Indică începutul unui bloc tip ResNeXt, folosind Instance Normalization.
# InstanceNorm is preferred over BatchNorm here as radio signals exhibit high per-sample noise variance # Comentariu original: Explică preferința pt InstanceNorm datorită zgomotului masiv.
# InstanceNorm ensures features are normalized within each image's specific noise floor, preventing batch-level statistics from being skewed by outliers # Comentariu original: Detaliază protejarea setului împotriva extremelor matematice.
class ResNeXtBlock(nn.Module): # Definește clasa ResNeXtBlock care moștenește proprietățile modulului de rețea neurală PyTorch, creând arhitectura blocului 1D de rafinare.
    def __init__(self, in_channels, growth_rate=128, cardinality=32): # Constructorul definește numărul de canale primite, numărul de filtre intermediare (growth_rate) și grupurile de convoluție (cardinality).
        super(ResNeXtBlock, self).__init__() # Apelează inițializatorul clasei părinte nn.Module, pregătind instanța rețelei în backend-ul PyTorch.
        self.in1 = nn.InstanceNorm1d(in_channels) # Setează primul strat de normalizare 1D, izolând matematic media și deviația per fiecare eșantion individual.
        self.conv1 = nn.Conv1d(in_channels, growth_rate, kernel_size=3, padding=1, groups=cardinality, bias=False) # Prima convoluție 1D grupată în 32 părți (găsește patternuri distincte pe axa temporală); nu folosește bias pt că InstanceNorm îl anulează oricum.
        self.in2 = nn.InstanceNorm1d(growth_rate) # Setează al doilea strat de normalizare 1D, aplicat intermediar pe rezultatul primelor 128 canale (growth_rate).
        self.conv2 = nn.Conv1d(growth_rate, growth_rate, kernel_size=3, padding=1, groups=cardinality, bias=False) # A doua convoluție 1D grupată care aprofundează trăsăturile, returnând același număr de canale temporale.

    def forward(self, x): # Definește metoda care direcționează traseul datelor matematice pe rând prin funcțiile setate în constructor.
        identity = x # Salvează în memorie tensorul de intrare nealterat pentru mecanismul de skip-connection (conexiune reziduală).
        out = self.conv1(F.gelu(self.in1(x))) # Aplică pe rând: normalizarea per instanță, activarea non-liniară GELU și apoi prima convoluție 1D grupată.
        out = self.conv2(F.gelu(self.in2(out))) # Aplică normalizarea, activarea GELU și a doua convoluție pe ieșirea obținută din stratul anterior.
        # Standard residual path to facilitate gradient flow during backpropagation # Comentariu original: Subliniază existența rutei reziduale pt protejarea gradientului în backpropagation.
        if identity.shape[1] != out.shape[1]: # Măsură de siguranță structurală: verifică dacă nu cumva convoluțiile au tăiat sau mărit accidental numărul de canale finale.
            return out # Dacă formele nu mai corespund, blochează adunarea reziduală și continuă execuția doar cu tensorul alterat.
        return out + identity # Combină (adună valorile pixel cu pixel) intrarea nealterată cu ieșirea procesată, protejând informația inițială și rezolvând pierderea de gradient.

class V8Net(nn.Module): # Definește entitatea principală (rețeaua hibridă) ce combină straturi CNN și straturi secvențiale RNN pentru numărarea corectă a impulsurilor.
    def __init__(self, d_model=128): # Metoda constructoare, primește 'd_model=128' care setează norma principală de 128 canale pt comunicația dintre componente.
        super(V8Net, self).__init__() # Rulează setup-ul obligatoriu din backend-ul PyTorch pentru activarea graficului de derivare computațională.
        # Learnable Gamma parameter implementing a differentiable power-law transform # Comentariu original: Argumentează prezența transformării de putere.
        self.gamma = nn.Parameter(torch.ones(1) * 0.5) # Declară pe Gamma ca pe un tensor încapsulat într-un parametru derivabil de către AdamW, valorizat la start cu 0.5 pentru alterare logică a contrastului.

        # This architectural inductive bias is designed to detect pulses of varying temporal widths while maintaining spatial # Comentariu original
        # separability to reject horizontal noise # Comentariu original: Explică funcția formelor nesimetrice din ramurile următoare.
        self.branch1 = nn.Conv2d(1, 32, kernel_size=(3, 1), padding=(1, 0), bias=False) # Inițiază prima lentilă de scanare verticală mică (înaltă de 3, lățime 1) ignorând tiparul orizontal; returnează 32 canale.
        self.branch2 = nn.Conv2d(1, 32, kernel_size=(7, 1), padding=(3, 0), bias=False) # A doua lentilă, detectând impulsuri de lungime 7, eliminând deviația orizontală; returnează 32 canale.
        self.branch3 = nn.Conv2d(1, 32, kernel_size=(11, 1), padding=(5, 0), bias=False) # A treia lentilă, izolând impulsuri medii de 11 pixeli înălțime.
        self.branch4 = nn.Conv2d(1, 32, kernel_size=(15, 1), padding=(7, 0), bias=False) # A patra lentilă asimetrică ce urmărește impulsuri verticale colosale de 15 pixeli înălțime.

        self.stem_in = nn.InstanceNorm2d(128) # Pregătește normalizarea hărții 2D combinate obținute după unirea celor 4 ramuri (4x32=128 canale).
        self.stem_conv = nn.Conv2d(128, d_model, kernel_size=(1, 3), padding=(0, 1), bias=False) # O ultimă convoluție orizontală pentru a unifica logica hărților extrase, trecând la cele 128 canale finale latente.
        self.pool = nn.MaxPool2d(kernel_size=(1, 2)) # Strânge harta pe lățime la jumătate, preluând valorile cele mai stridente ale semnalului găsit.

        # Dimensionality reduction to transition from spatial features to a temporal sequence # Comentariu original: Anunță faza de turtire 2D->1D.
        self.width_pool = nn.AdaptiveAvgPool2d((128, 1)) # Instrumentul cheie care forțează lățimea întregii imagini să colapseze într-un singur vector 1D (media pixelilor pe lățime).

        # Bi-Directional GRU models the task as a global sequence tallying problem # Comentariu original: Explică rolul decizional al rețelei recurente.
        # Scanning in both directions provides the temporal context necessary for accurate pulse accumulation regardless of horizontal position # Comentariu original: Scanează tur-retur pentru a nu omite impulsuri.
        self.rnn = nn.GRU(d_model, 128, num_layers=2, bidirectional=True, batch_first=True, dropout=0.2) # Rețeaua propriu-zisă de numărare, citește 1D simultan de la stânga la dreapta și invers, aplicând și o ștergere (dropout 20%) preventivă a conexiunilor slabe.

        # Post-RNN refinement layers using 1D convolutions # Comentariu original: Anunță pasul de rafinare logică a vectorului temporal numărat.
        self.dense_init = nn.Conv1d(256, 256, kernel_size=3, padding=1) # Strat pregătitor după RNN (256 vine de la 128 * 2 direcții din GRU), aplicând o glisare de înțelegere pe vectorul 1D rezultat.
        self.block1 = ResNeXtBlock(256, 256) # Introduce primul filtru adânc de verificare 1D pt a sedimenta legăturile dintre pașii secvențiali identificați.
        self.block2 = ResNeXtBlock(256, 256) # Al doilea bloc adânc pt finalizarea procesului deducerii trăsăturilor 1D.

        self.avgpool = nn.AdaptiveAvgPool1d(1) # Agregează tot ansamblul de 1D temporal stors, făcând o ultimă medie matematică pe toate nodurile temporale într-un singur punct fix.
        self.shared = nn.Linear(256, 256) # Trece output-ul agreat printr-o proiecție liniară generală de 256 ponderi pentru mixarea trăsăturilor înainte de divizarea output-urilor.

        # Dual-Head: Ordinal classification and regression head # Comentariu original: Identifică sistemul bifurcat de decizie, tratând numărarea ca limită vs regresie continuă.
        self.ordinal_head = nn.Linear(256, 4) # Bifurcația 1: Strat liniar ce prezice strict posibilitatea depășirii a 4 trepte logice separate (este >=2?, este >=3? etc).
        self.regress_head = nn.Linear(256, 1) # Bifurcația 2: Strat liniar ce calculează precis un singur număr, indicând pur și simplu distanța/estimarea continuă a numărului de impulsuri.

    def forward(self, x): # Procesul pas-cu-pas al prelucrării imaginilor (tensorului) în inferența reală din graf. Parametrul 'x' reprezintă lotul brut.
        # Differentiable contrast adjustment via sigmoid-scaled power transformation # Comentariu original.
        x = torch.pow(torch.clamp(x, min=1e-6), torch.sigmoid(self.gamma)) # Transformarea dinamică ce anulează zgomotul (aplicând protecție min=1e-6 pt a evita NaN-uri) prin ridicarea pixelilor la puterea stabilită de rețea.

        # Concurrent multi-scale feature extraction # Comentariu original: Scanează pe paralela cu cele 4 mărimi de kernel.
        x1 = self.branch1(x) # Răspunsul matematic al extragerii liniilor de impuls cele mai scurte.
        x2 = self.branch2(x) # Răspunsul la scanarea cu filtru mediocru inferior de impulsuri.
        x3 = self.branch3(x) # Răspunsul la scanarea asimetrică medie-superioară.
        x4 = self.branch4(x) # Rezultatul căutării liniilor verticale gigantice ce intersectează imaginea.
        x = torch.cat([x1, x2, x3, x4], dim=1) # Unește toate nivelurile dimensionale de impuls identificate într-o "pilă" consolidată pe dimensiunea 1 (canale).
        x = F.gelu(self.stem_in(x)) # Curăță nivelul de zgomot al noii entități obținute (InstanceNorm) și aplică neliniaritatea gaussiană.
        x = self.pool(F.gelu(self.stem_conv(x))) # Adună informația și condesează orizontal hărțile prin convoluție liniară, GELU și MaxPool (scurtând tensorul la lățime).

        # Squeeze vertical dimension to prepare for sequential processing (Batch, Width, Channels) # Comentariu original: Elimină redundanța matricii.
        x = self.width_pool(x).squeeze(-1).permute(0, 2, 1) # Reduce hărțile 2D, elimină o axă nulă (squeeze) și rotește dimensiunile tensorului pentru compatibilitate cu RNN (pregătire axă temporală).

        x, _ = self.rnn(x) # Pătrunde tensorul 1D în rețeaua memoriei bidirecționale, stocând secvențial rezultatul logic (variabila 2 'hidden state' _ este aruncată pt că nu avem nevoie de ea).
        x = x.permute(0, 2, 1) # Rotește dimensiunea timpului cu canalul, așezând formatul datelor necesar stratului convoluțional unghiular 1D (Conv1d cere [Batch, Channel, Length]).

        x = self.dense_init(x) # Pătrunde prin convoluția de stabilizare 1D, amestecând datele de la cele două căi direcționale ale GRU-ului.
        x = self.block1(x) # Pătrunde prin primul analizor rezidual profund 1D, menținând un semnal pur curățat.
        x = self.block2(x) # Pătrunde prin al doilea filtru rezidual aprofundat, finalizând complet prelucrarea vectorială în linie.

        x = self.avgpool(x).squeeze(-1) # Mediază toate rezultatele secvenței într-un unic număr fix pe fiecare dintre cele 256 de trăsături finale latente, reducând dimensionalitatea totală la [B, 256].
        x = F.gelu(self.shared(x)) # Interconectează cele 256 de noduri la nivel semantic superior prin multiplicare neuronală, limitând valorile negative via GELU.
        return self.ordinal_head(x), self.regress_head(x) # Scoate afară decizia scindată: tabloul probabilităților pentru numărare ordinală și, pe lângă asta, estimarea singulară scalară.

class RadioDataset(Dataset): # Extinderea clasei Dataset a sistemului PyTorch pentru a-i spune modelului exact cum să încarce o imagine și etichetele ei de pe partiția hard disk-ului.
    def __init__(self, df, is_train=True): # Constructorul ce interoghează setul primit (df - un Pandas DataFrame cu indici și nume) și știe dacă procesul e setat pe Antrenament (True) sau Validare (False).
        self.df = df # Salvează registrul intern cu id-urile fișierelor per acest dataset creat punctual.
        self.is_train = is_train # Reține starea flagului boolean pentru a ști dacă să activeze metode de trișare prin data augmentation.

    def __len__(self): # Returnează dimensiunea globală a eșantionului reținut curent. PyTorch va chema funcția asta constant la loop-uri.
        return len(self.df) # Evaluează lungimea DataFrame-ului pe axa y (numărul de rânduri/imagini din folder predate rețelei).

    def __getitem__(self, idx): # Instrucțiuni explicite despre CUM se prepară și servește exact ONE item (o imagine și targetul ei) din memoria hardware dat fiind un Index.
        row = self.df.iloc[idx] # Accesează metadatele asociate rândului tabelar cu numărul indexului curent.
        img_id, label = row['id'], int(row['label']) # Extrage șirul de caractere reprezentând numele fișierului de citit și eticheta de evaluare curentă convertită forțat de siguranță la întreg.
        is_pseudo = row.get('is_pseudo', 0) # Analizează baza de date ca să vadă dacă datele curente sunt inventate/prezise de AI (is_pseudo=1) luând 0 ca valoare de încredere deplină (sunt date umane) implicit.

        # Search both train and test directories to support semi-supervised pseudo-labeling # Comentariu original: Pentru că datele artificiale sunt efectiv imagini de testare preluată fizic, trebuie găsite acolo.
        img_path = os.path.join(os.path.dirname(__file__), "..", "data", "train", img_id) # Configurează directiva completă a locului fizic al imaginii prezumat pe HDD în fișierul principal 'train'.
        if not os.path.exists(img_path): # Execută condițional o verificare hardware: dacă scriptul dă fail (nu găsește fișierul la path-ul indicat)...
            img_path = os.path.join(os.path.dirname(__file__), "..", "data", "test", img_id) # ...presupune că este o etichetă falsă luată din fișierul de test, deci suprascrie path-ul de căutare acolo.

        image = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE) # Dezarhivează matricea de pixeli folosind motorul super rapid OpenCV forțând citirea cu spectru neutru alb-negru.
        if image is None: # Rutina fundamentală de protejare la crash-uri de IO System (Dacă imaginea curentă chiar este lipsă la apel/coruptă intern)...
            image = np.zeros((128, 55), dtype=np.uint8) # ...simulează (generează) instant o imagine oarbă (o matrice numpy 100% neagră standard 128x55) care salvează execuția.

        if self.is_train: # Execută filtrul de regularizare hardware-side strict numai dacă setul actual aparține datelor destinate memorării de antrenament.
            # Horizontal rolling enforces temporal invariance # Comentariu original: Modelul capătă invarianță temporală deplasând datele random stg-dr (rolling).
            image = np.roll(image, np.random.randint(-20, 20), axis=1) # Rulează pixelii ciclic pe axa X (orizontală) tăind marginile cu numere randomizate [ -20, 20 ] ca impulsurile să nu aibă intervale de debut fixate temporal.
            # Vertical scaling simulates duration variance and frequency drift # Comentariu original: Scalarea forțată simulează modificări în driftul frecvențelor zgomotelor radio.
            if np.random.rand() > 0.7: # Aplică cu o forță de probabilitate de ~30% următoarea logică destructivă peste augmentare.
                h, w = image.shape # Măsoară parametrii matriciali originali curent deformați (Înălțimea = 128, Lățimea = 55).
                scale = np.random.uniform(0.9, 1.1) # Generează un index aleatoriu al devierii de scalare pe plaja flexibilă a contractării/dilatării zgomotelor (~10% deviație max).
                image = cv2.resize(image, (w, int(h * scale))) # Trage de imagine strict pe coordonata Y modificându-i dimensiunile fizice prin interpolare cv2.
                if scale > 1: # Previne o imagine alungită colosal care s-ar bloca în tensorul static al rețelei neurale procedând la crop:
                    image = image[:h, :] # Taie partea de sub limite tăind din index zero până la dimensiunea optimă veche max(h=128), aruncând restul gunoiului pe y.
                else: # În schimb, dacă procentajul de scalare a micșorat imaginea lăsând un spațiu liber invalid (tensor size mismatch)...
                    image = np.pad(image, ((0, h - image.shape[0]), (0, 0)), mode='constant') # ...lipsește spațiile goale cu margine adăugată din matrice folosind padding-uri negre constante pe baza h.

        image = image.astype(np.float32) / 255.0 # Reduce imaginea de tip byte (interval matematic din memorie ram integer între [0..255]) la spațiu zecimal flotant [0.0..1.0] util tensorilor de model ai Pytorch.

        # Ordinal thresholds for classification # Comentariu original: Traduce logica claselor discrete arbitrare în trepte logice cumulate pentru capătul dual de rețea.
        ordinal_label = np.zeros(4, dtype=np.float32) # Alocă static un vector nul pur (4 elemente setate cu 0 flotant logic) folosit drept schelet de verificare praguri ordinale [>1?, >2?, >3?, >4?].
        for i in range(4): # Construiește o buclă repetitivă ce verifică independent adevărul logic la limită din structura etichetelor.
            if label > (i + 1): # Logică iterativă: Dacă label-ul țintă e 3 de exemplu, depășește pasul indexului limită minim acceptabil (adică prag1 și prag2)?
                ordinal_label[i] = 1 # Înlocuiește răspunsul oarbă negativ (0) cu afirmativ complet (1.0), indicând certitudinea că valoarea depășește acea diviziune de scară ierarhizată.
        return torch.from_numpy(np.expand_dims(image, 0)), torch.tensor(ordinal_label), torch.tensor([float(label)]), torch.tensor([float(is_pseudo)]) # Transformă datele în tensori compatibili Pytorch returnând lotul complet de 4 valori per element: imaginea cu o axă adăugată, ordinea cumulativă, scalarul label continuu, markerul de confidență.


# Mixup regularization to promote decision surface smoothing # Comentariu original: Tehnica matematică a intercalării pixelilor pentru stabilizarea suprafeței rețelei în generalizare.
def mixup_data(x, y_ord, y_reg, alpha=0.4): # Definește metoda augmentării prin contopirea proporțională alocând parametri tensorilor loturilor plus o forță gamma de deviație impusă.
    lam = np.random.beta(alpha, alpha) if alpha > 0 else 1 # Extrage indicele de mixare `lambda` bazat pe distribuția probabilității curbei Beta, păstrând indexul intact la 1 în cazul limitelor dezactivate.
    batch_size = x.size()[0] # Calculează instant dimensiunea lotului primar, pe baza primei dimensiuni fizice din vectorul matriceal x.
    index = torch.randperm(batch_size).to(x.device) # Generază rapid o listă integrată aleatorie amestecată complet a tuturor vectorilor din acel grup setându-i direct pe GPU pentru viteză.
    mixed_x = lam * x + (1 - lam) * x[index, :] # Amestecă brutal suprafața pozelor (A și B permutată) la procentaje exacte impuse prin deviația lam (exemplu: 30% x si 70% B permutată).
    return mixed_x, y_ord, y_ord[index], y_reg, y_reg[index], lam # Exportă rezultatul suprapus simultan cu etichetele duale despărțite A și B din vectori indexați și trimite mai departe factorul.


def train_fold_on_modal(fold_id, train_indices, val_indices, mixup_alpha=0.4): # Inițiază ciclul absolut (pipeline-ul de date curat), coordonat separat doar pentru o instanță divizată cross-valid (Fold X) impunând forțele parametrizate.
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu") # Validează hardware-ul preexistent pe placa de bază curentă cu posibilități Compute Nvidia; trece modelul cu tot cu proces pe CPU dacă interogarea lipsește.

    base_dir = os.path.dirname(__file__) # Formează un reper fizic general cu calea folderului actual de lucru ca să nu rătăcească citirea relativă indiferent de unde se rulează fișierul cod sursă terminal.
    df_base = pd.read_csv(os.path.join(base_dir, "..", "data", "train.csv")) # Combină string-uri cu directoare sistem deasupra unui folder și citește registrul complet global de date (CSV originar de antrenament).
    df_base['is_pseudo'] = 0 # Implantează un stâlp de referință intern (o coloană unică) setat global la 0 informând modelul că datele de aici au garantată integritatea.

    # Integrate high-confidence predictions from previous iterations # Comentariu original: Suplimentează modelul preluând previziunile de grad ridicat de acuratețe obținute pe teste în logica pre-SWA.
    pseudo_df = pd.read_csv(os.path.join(base_dir, "..", "submission.csv")) # Deschide arhiva predicțiilor modelului predecesor stocate pe disk în format csv direct.
    pseudo_df['is_pseudo'] = 1 # Marcheză toate liniile acestui tabel nou forțat cu valoarea de alarmă 1 ca procesul loss să aplice o pedepsire matematică ponderată reducerii de efect al erorilor.

    train_df = pd.concat([df_base.iloc[train_indices], pseudo_df], ignore_index=True) # Acoperă lipirea matriceală (concatenare internă pandas) a setului brut (tăiat prin subsetul de Train) cu toată colecția inventată artificial resetând id-ul.
    val_df = df_base.iloc[val_indices] # Selectează sub-diviziunea matricii original exclusiv prin cheile unice menite validării, fără alterare de la surse cu pseudo etichete instabile.

    train_loader = DataLoader(RadioDataset(train_df, True), batch_size=64, shuffle=True, num_workers=4) # Generează constructorul iterativ iterabil, extrăgând permanent prin prelucrare ramificată pe 4 threaduri loturi fixe a câte 64 imagini amestecate dinamic non-secvențial.
    val_loader = DataLoader(RadioDataset(val_df, False), batch_size=64, shuffle=False, num_workers=4) # Execută același procedeu constant predictibil pt grupele secvențiale rezervate sistemului izolat de validare.

    model = V8Net().to(device) # Transferă întreaga instanță complexă instruită mai devreme structural și matematic și plasează structura logică Pytorch în adresa fizică de procesare grafică.
    optimizer = optim.AdamW(model.parameters(), lr=1e-3, weight_decay=0.01) # Anunță structurii managerul AdamW care operează cu vectorii weight, aplicând o rata generala a greșelii și pedeapsa fixată matematic împotriva inflației exagerate a matricii izolate (0.01 penalitate de rețea).
    # OneCycleLR policy for rapid convergence and super-convergence stability # Comentariu original: Subliniază tehnica iterativă a limitării planificatorului OneCycle ca garant pentru evitare depresiunilor topologice de învățare.
    scheduler = optim.lr_scheduler.OneCycleLR(optimizer, max_lr=2e-3, epochs=130, steps_per_epoch=len(train_loader)) # Modulatorul curbei ratei logice - dictează iterativ de la AdamW o formă clopot ce urcă lin până la factorul limită superior permis și decelerează continuu timp de cele 130 de seturi succesive de blocuri globale.

    scaler = torch.amp.GradScaler('cuda' if device.type == 'cuda' else 'cpu', enabled=device.type == 'cuda') # Deschide sistemul inteligent automatizat prin GradScaler Pytorch care alternează calculele la scară float16 / float32 pt scutirea capacităților VRAM grafice permițând batching optim extins.

    # SWA find the center of a flat loss region # Comentariu original: SWA funcționează combinând date pentru a izola rețeaua vizualizând un centru de greutate mai domol / flat al suprafeței totale de eroare.
    swa_model = optim.swa_utils.AveragedModel(model) # Setează utilitarul de copiere ascuns al arhitecturii de model de bază V8Net destinat calculării mediilor vectoriale de ponderi la fiecare pas pre-ales ca prag declanșator.
    swa_start = 100 # Reglează bariera matematică epocală limită (borna 100) la care sistemul declanșează agregarea copiilor SWA de la modelul dominant curent pentru netezire.

    best_acc = 0 # Resetează și reține scalar recordul de performanță validat pe evaluarea cross-validation iterată la Fold.
    for epoch in range(130): # Lansează loop-ul imens primar pentru parcurgerea completă iterată liniar a seturilor temporale trecând 130 repetări la rând prin întregul set pre-programat train_loader.
        model.train() # Asigură funcționarea modelului curent informând stratificările ca DropOut și InstanceNorm2d că se folosesc de un set ce necesită generare log gradient în backward phase.
        for img, ord_target, reg_target, is_pseudo in train_loader: # Extrage destructurat cei 4 vectori individuali transmiși explicit prin loader prelucrând din iterabil loturile la capacitate limită (64).
            img, ord_target, reg_target, is_pseudo = img.to(device), ord_target.to(device), reg_target.to(device), is_pseudo.to(device) # Migrează constant datele lotului (variabile locale temporare iterabile batch) spre controller-ul ram al unității fizice GPU asociate.
            img, ord_a, ord_b, reg_a, reg_b, lam = mixup_data(img, ord_target, reg_target, mixup_alpha) # Execută transformarea regularizării impuse la pas preluând pozele contopite direct prin metoda Mixup descrisă mai devreme.

            optimizer.zero_grad() # Curăță de la 0 registrul de adunare din derivata rețelei neuronale preîntâmpinând combinarea logicii gradientului iterațiilor de calcul trecute direct din optimizatorul Adam.
            with torch.amp.autocast('cuda' if device.type == 'cuda' else 'cpu', enabled=device.type == 'cuda'): # Aplică filtrul temporal AutoCast blocant izolat Pytorch pentru procesul precis mixt executând operațiuni rapide 16b (forward process).
                ord_out, reg_out = model(img) # Feedforward: Aruncă batch-ul amestecat la gura canalului de intrare V8Net recepționând predictiv ambele tablouri output decuplate la coadă din modelul hibrid (head1: ordinal, head2: regr).

                # Trust real ground truth more than pseudo-labels (0.8) # Comentariu original: Prioritizează nivelul datelor umane de calibru superior oferindu-le un vector critic absolut la corectare (ponderi limitate vs depline).
                weight = torch.where(is_pseudo > 0.5, 0.8, 1.0) # Procesează un tensor logic folosind o decizie unde un 1 (este_pseudo) provoacă un downgrade global la valoarea forțată minimă 0.8 de credibilitate pt cost loss; altfel acordă respect deplin (1.0).

                loss_ord = lam * F.binary_cross_entropy_with_logits(ord_out, ord_a, reduction='none').mean(1) + \
                           (1 - lam) * F.binary_cross_entropy_with_logits(ord_out, ord_b, reduction='none').mean(1) # Calculează costul erorilor capului ierarhic binar ponderând dinamic cu logica factorului Mixup deviat calculând o BCE interpolată pt eticheta originală plus cea fantomă amestecată.
                loss_reg = lam * F.huber_loss(reg_out, reg_a, reduction='none').flatten() + \
                           (1 - lam) * F.huber_loss(reg_out, reg_b, reduction='none').flatten() # Aplică același principiu dual loss-ului interpolat de regresie trecând prin deviația ponderilor eronate mari penalizate fin prin algoritm HuberLoss.

                # Huber loss coefficient normalizes regression gradients against categorical gradients # Comentariu original: Evidențiază ponderea balanței folosite la normalizare prin coeficienți echilibrând magnitudinele capetelor.
                loss = ((loss_ord + 0.5 * loss_reg) * weight.flatten()).mean() # Unește formele prin aplicare a forței relative redusă parțial a lui reg (în jumătate 0.5 multiplicare) peste ordinal loss adunând impactul limitat de credibilitate pseudodate făcând apoi un total general mean() pur logic pt evaluare finală eroare nod terminal.

            scaler.scale(loss).backward() # Multiplică matematic cantitatea loss cu factor constant GradScaler trimițând graficul Pytorch pe dos spre stratul stem inițial pentru calcul gradient al tensorilor derivați din sistem (backpropagate step).
            nn.utils.clip_grad_norm_(model.parameters(), 1.0) # Blochează o instabilitate severă din matematica erorii trunchiând derivatele maxime admise artificial ca gradientul curent obținut pe model să nu explodeze colosal accidental tăindu-l la maxim 1 global norm logic.
            scaler.step(optimizer) # Activează treapta de adaptare la cerere a sistemului AdamW actualizând prin scădere gradienții tăiați din suprafața matricială a V8Net direct din rețea.
            scaler.update() # Reface calculul multiplicatorului auto-amorf al utilitarului GradScaler trecându-l cu o iterație în față.
            scheduler.step() # Notifică logic OneCycleLR că procesul de corectare pentru batch curent a survenit, avansând în matrice poziția formei curbei ratei dinamice.

        if epoch >= swa_start: # Evaluați dacă momentul antrenării secvențiale brute a penetrat plafonul etapei optime terminale dictat prin setarea SWA.
            swa_model.update_parameters(model) # Integrează o altă medie adunată logic de pe parametrii de greutate formați tocmai trecând la un cumul general vectorizat mai dens în centrul optimizării de fond asigurat de utilitarul AveragedModel.

        model.eval() # Sistematizează transformarea proprietăților graficului mutând structura neurală pre-antrenată de funcții inutile validării intrând în faza conservatoare izolată.
        correct, total = 0, 0 # Desemnează două spații cu valori oarbe la inițiere responsabile pt determinarea fracțiunilor rapoartelor predictive valide per o rulație.
        with torch.no_grad(): # Supune modulul de rulare Pytorch spre inferență directă forțând engine-ul grafic să ignore total memorarea matricilor temporale și pașii derivați reducând load-ul masiv al GPU vram-ului.
            for img, _, labels, _ in val_loader: # Iterăm prin subsetul restrâns lipsit de amestec random/artificial alocat setului global exclusiv curat destinat a fi folosit pt testarea de anduranță.
                img, labels = img.to(device), labels.to(device) # Culege din variabila indexată val_loader doar loturile cu tensorul de imagine și răspuns final curat plasate imediat în spațiul rezervat fizic de GPU hardware.
                ord_out, _ = model(img) # Invocă sistemul neural (mod predictiv secvențial eval) aruncând valorile brute generând la suprafață matriceala logit pt decizii fără regresie din head secund ascuns la output explicit ('_').
                # Sum of sigmoid thresholds exceeding 0.5 + 1 offset # Comentariu original: Relevă operația finalizării sumei capătului binar trecându-l în evaluare ordinala offset adunata matematic plus unitate primara.
                preds = (torch.sigmoid(ord_out) > 0.5).sum(dim=1) + 1 # Determină limitat logic ca răspunsul fiecărui grup nodular liniar transformat în probabilitate Sigmoid ce a trecut examenul de >50% prag minim la afirmare să contorizeze la clasa numerică globală adunând index offset de limită minimă teoretică.
                correct += (preds == labels.squeeze(-1)).sum().item() # Agregează cumulând sumat cantitatea unde rezultatul prezis corespunde unu la unu pe un tensor complet la un vector identic eliberat din squeeze cu index țintă total de potrivire.
                total += labels.size(0) # Strânge loturile analizate trecute fizic în index global din instanța dimensională la pas mărind baza fracției pt determinare.
        acc = correct / total # Formează ponderea de raționare matematică de succes ca și divizare între răspunsul perfect corect asigurat pe instanțe și capacitatea setului val actual.
        if acc > best_acc and epoch < swa_start: # Formează clauza excepțională dictând dacă o iterație din fază neprelucrată final SWA a atins performanța maximală absolută a procesului evaluativ Fold limitată doar pe stadiul de bază modelului brut.
            best_acc = acc # Acordă un nou scalar de record oficial stocat in afara limitărilor în caz că progresul instanței depășește faza trecută.
        if (epoch + 1) % 10 == 0: # Limitează afișarea statusului procesorului către log terminal vizual prin interogarea de modulo doar la iterațiile perfect rotunde decadale evitând suprasolicitarea fluxului informatic pe interfață text.
            print(f"Fold {fold_id} | Ep {epoch + 1} | Acc: {acc:.4f} (Best: {best_acc:.4f})") # Trimite string formatat spre afișaj descriind lotul curent rulat și eficiența ultimului model brut cu pragul final de excelență limitat pe fracțiunile decize zecimal din float output direct pe ecran.

    swa_model.eval() # Schimbă modelul media general calculat de tip ansamblu plat SWA spre blocul pur de citire fixă a parametrilor trecând din regim intern constructiv spre rutină inferențială izolată.
    correct, total = 0, 0 # Resetează indexul statisticilor locale la valorile vectorilor limită oarbe predefinite pt sistemul nou evaluativ.
    with torch.no_grad(): # Elimină de la procesare grafică calcularea sistemelor vectoriale matriciale asigurând cel mai bun răspuns iterativ la capacitate pur predictibilă limitând cererea termică și de putere hardware al GPU.
        for img, _, labels, _ in val_loader: # Rotește pentru a finala runda la un nivel pur de inferență tot datasetul de tip Validation izolat anterior și nesupus la DataAug.
            img, labels = img.to(device), labels.to(device) # Repostează secvențial fluxurile la adresa logică specificată direct alocatorilor GPU prezenți pe PC host.
            ord_out, _ = swa_model(img) # Procesează cu noul motor predictiv mediat model de rezistență mare SWA tensorul obținând rezultatele curbe de siguranță optimă la nodul superior final ascunzând capul 2 eronat regresiv brut matematic.
            preds = (torch.sigmoid(ord_out) > 0.5).sum(dim=1) + 1 # Repetă fluxul de limitare matematic logic preluând logitezi cu valori clare ordinale limitative asigurate plus constant offset de unificare clasificare la clasă uman corelată matematic predictivă.
            correct += (preds == labels.squeeze(-1)).sum().item() # Agregează sumar suma potrivirilor exacte 1:1 evaluate intern stivuind index de răspuns reușit valid local pe instanță.
            total += labels.size(0) # Ajustează capacitatea setului val general ca vector divisor comun de cantitate.
    swa_acc = correct / total # Divizează suma corectă a noului test izolat la baza vectorului de bază generând index total mediat decizional pe procent SWA form general asigurat flat minimum validat fixat absolut.

    weights_dir = os.path.join(base_dir, "..", "weights", "v8") # Stabilește ierarhia directoarelor destinate conservării logicii finale format model greutăți rețele locale izolate referință V8 fix ierarhie structurată pe proiect local root host machine format OS specific predefinit ca path index direct absolut dir pathing formatat universal preexistent codificat local la sursă OS preluând os path direct file format dir name struct location folder base.
    os.makedirs(weights_dir, exist_ok=True) # Trimite cerere logică nivel hardware system OS solicitând generarea la cerere dacă structura limită lipsește validând indexarea directă ignorând generarea multiplă redundantă protejată dacă dir e deja ok valid.
    # Save optimized SWA parameters # Comentariu original: Semnalează punctul limită de blocare fizică pe HD memorie persistentă format parametri rețea generați antrenament stabil.
    torch.save(swa_model.module.state_dict() if hasattr(swa_model, 'module') else swa_model.state_dict(), \
               os.path.join(weights_dir, f"fold_{fold_id}.pth")) # Exportă fizic starea optimizată stabilă a întregului set mediat de matrice weight SWA a modelului sub structura clasică izolat la index cu suport fallback limitat dacă este setat pt paralelizare cu prefix Pytorch nativ .pth dict structure export system save module.

    return max(best_acc, swa_acc) # Soluționează rutină transmițând înapoi vector maximal ca etichetă dominantă prețioasă între best clasic limitat iterativ test loop sau final media stabil SWA garant.


def main(): # Stabilește blocul izolat inițiator al execuției de rutină centrală din program.
    df_path = os.path.join(os.path.dirname(__file__), "..", "data", "train.csv") # Indexează sursa pură preexistentă a CSV etichetare ground zero referențial setat la o adresă stabilă pe hard la execuție în raport predefinit logic local curent base OS direct link set index file open path loc format data file test target local path link format structure string base ref.
    df = pd.read_csv(df_path) # Transferă baza informațională etichetată tabelar predefinit structurat pe o variabilă nativă logic indexabilă rapid sub tip format DataFrame bibliotecă integrată pandas.
    kf = KFold(n_splits=5, shuffle=True) # Configurează algoritmul partițional logic impunând ca sistem limitativ izolare validare iterativ pe 5 subseturi unice cu vector de randomizare izolat pre test start protecție ordine listă fixă iterabilă aleator limitat set test local amestec general.
    fold_inputs = [(f, t, v) for f, (t, v) in enumerate(kf.split(df))] # Generează secvențial structura limitativ indexată despachetând element local form id fold și tuple indexări pt tren set valid set mapate limitat tuple liste index list map generare list format intern tuple enumerat limit loop iterator loop nativ logic array iter index local loop for map list gen enumerate set list limit format list logic form set.

    results = [] # Declanșează în memorie o listă nulă pre-receptivă ca bază pentru retenția statistică post rulare secvențială individuală izolare total calcul sistem general evaluare loop.
    for inputs in fold_inputs: # Setează o iterație unghiulară limitativă executând în loop logica seturilor despachetate trecând un index de list limit pe variabilă test.
        res = train_fold_on_modal(*inputs) # Direcționează funcția master limit test apelând argumentele unpackate explicit și delegă răspuns float în memorie ca return eval vector logic.
        results.append(res) # Lipsește un element adiacent la lista log pre alocat extinzând stocajul valid calcul final.
    print(f"\nFinal V8 Mean CV Acc: {np.mean(results):.4f}") # Formatează un print final mediat aritmetic calculat de modul extern numpy prelucrând din float array cu limit zecimal fix la punct format output terminal vizual text log final logic limit console afișaj rezultat.


if __name__ == "__main__": # Construcție logică specială limbaj Python blocant execuție script secundar la apel import limitând rulare izolat main explicit dacă nu modul derivat de apel OS specific la root test exec path main system call rutine.
    main() # Execută funcția global izolat declanșator start structură total rețea script logic call pre direct root block logic run system flow root iter main eval exec system rule run trigger point end point call.