# Tema 1 CAVA - Calculator Automat de Scor (Ingenious)

## Librarii necesare

Solutia utilizeaza Python 3 (testat pe Python 3.14.0) si urmatoarele biblioteci:
- `opencv-python` (`4.13.0`)
- `numpy` (`2.4.3`)
- `matplotlib` (`3.10.8`)

Instalare:
```bash
pip install opencv-python numpy matplotlib
```

## Instructiuni de rulare

### 1. Precalcularea coordonatelor tablei (optional, fisierele JSON sunt deja incluse)
Genereaza `board/hex_coordinates.json` si verifica graful tablei (`board/board_cells.json`):
```bash
python precalculations.py
```

### 2. Rularea completa pe un set de imagini (Antrenare / Testare)
Proceseaza jocurile din `<director_table_joc>`, potriveste tabelele de scor din `<director_table_scor>` si genereaza fisierele `<joc>_<mutare>.txt` si `<joc>_mapare_table_scor.txt` in `<director_iesire>`:
```bash
python main.py <director_table_joc> <director_table_scor> <director_iesire>
```
