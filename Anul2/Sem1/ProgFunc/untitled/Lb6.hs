data Fruct
  = Mar String Bool
  | Portocala String Int

ePortocalaDeSicilia :: Fruct -> Bool
ePortocalaDeSicilia (Mar _ _) = False
ePortocalaDeSicilia (Portocala "Tarocco" _) = True
ePortocalaDeSicilia (Portocala "Moro" _) = True
ePortocalaDeSicilia (Portocala "Sanguinello" _) = True

nrFeliiSicilia :: [Fruct] -> Int
nrFeliiSicilia list = foldl (+) 0 (map (\(Portocala _ n) -> n) (filter ePortocalaDeSicilia list))

hasWorms :: Fruct -> Int
hasWorms (Portocala _ _) = 0
hasWorms (Mar _ False) = 0
hasWorms (Mar _ True) = 1

nrMereViermi :: [Fruct] -> Int
nrMereViermi list = foldl (+) 0 (map hasWorms list)

type NumeA = String
type Rasa = String
data Animal = Pisica NumeA | Caine NumeA Rasa
    deriving Show

vorbeste :: Animal -> String
vorbeste (Pisica _) = "Meow!"
vorbeste (Caine _ _) = "Woof!"

rasa :: Animal -> Maybe String
rasa (Pisica _) = Nothing
rasa (Caine _ rasa) = Just rasa

data Linie = L [Int]
   deriving Show
data Matrice = M [Linie]
   deriving Show

verifica :: Matrice -> Int -> Bool
verifica (M matrix) n = foldl (&&) True (map (\(L li) -> n == sum li) matrix)

doarPozN :: Matrice -> Int -> Bool
doarPozN (M matrix) n = foldl (&&) True (map (\(L li) -> (length li == n) && (length (filter (> 0) li) == n)) matrix)

correct :: Matrice -> Bool
correct (M []) = True
correct (M (L x : xs)) = all (\(L y) -> length y == length x) xs

data Directie = N | NE | E | SE | S | SW | W | NW
    deriving Show
data Turtle = T (Float, Float) Directie
data Action = Step | Turn | Seq Command Command
data Command = Do Action | Repeat Action Int | Wait

step :: (Float, Float) -> Directie -> (Float, Float)
step (x, y) N = (x, y + 1)
step (x, y) NE = (x + 1, y + 1)
step (x, y) E = (x + 1, y)
step (x, y) SE = (x + 1, y - 1)
step (x, y) S = (x, y - 1)
step (x, y) SW = (x - 1, y - 1)
step (x, y) W = (x - 1, y)
step (x, y) NW = (x - 1, y + 1)

turn :: Directie -> Directie
turn N = NE
turn NE = E
turn E = SE
turn SE = S
turn S = SW
turn SW = W
turn W = NW
turn NW = N

getPizza :: Turtle -> [Command] -> (Float, Float)
getPizza (T (x, y) d) [] = (x, y)
getPizza (T (x, y) d) (Wait : ls) = getPizza (T (x, y) d) ls
getPizza (T (x, y) d) (Do Step : ls) = getPizza (T (step (x, y) d) d) ls
getPizza (T (x, y) d) (Do Turn : ls) = getPizza (T (x, y) (turn d)) ls
getPizza (T (x, y) d) (Do (Seq c1 c2) : ls) = getPizza (T (x, y) (turn d)) ([c1, c2] ++ ls)
getPizza (T (x, y) d) (Repeat Step 1 : ls) = getPizza (T (x, y) d) (Do Step : ls)
getPizza (T (x, y) d) (Repeat Step n : ls) = getPizza (T (step (x, y) d) d) (Repeat Step (n-1) : ls)
getPizza (T (x, y) d) (Repeat Turn 1 : ls) = getPizza (T (x, y) d) (Do Turn : ls)
getPizza (T (x, y) d) (Repeat Turn n : ls) = getPizza (T (x, y) (turn d)) (Repeat Turn (n-1) : ls)
getPizza (T (x, y) d) (Repeat (Seq c1 c2) 1 : ls) = getPizza (T (x, y) d) (Do (Seq c1 c2) : ls)
getPizza (T (x, y) d) (Repeat (Seq c1 c2) n : ls) = getPizza (T (x, y) d) ([c1, c2, (Repeat (Seq c1 c2) (n-1))] ++ ls)

combine :: [Command] -> Command
combine list = foldr (\c acc -> Do (Seq c acc)) Wait list

