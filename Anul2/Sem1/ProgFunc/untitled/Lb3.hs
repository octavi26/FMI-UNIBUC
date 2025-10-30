import Distribution.SPDX (LicenseId(AGPL_3_0_only, AFL_2_0))
verifL :: [Int] -> Bool
verifL [] = True
verifL [x] = False
verifL (h:t) = not (verifL t)

takefinal :: [Int] -> Int -> [Int]
takefinal x n = reverse . take n . reverse $ x

remove :: [Int] -> Int -> [Int]
remove x n = let len = length x in (take (n-1) x) ++ (takefinal x (len-n))

-- semiPareRec [0,2,1,7,8,56,17,18] == [0,1,4,28,9]
semiPareRec :: [Int] -> [Int]
semiPareRec [] = []
semiPareRec (h:t)
 | even h    = h `div` 2 : t'
 | otherwise = t'
 where t' = semiPareRec t

myreplicate :: a -> Int -> [a]
myreplicate x 0 = []
myreplicate x n = let t = myreplicate x (n-1) in x:t

sumImp :: [Integer] -> Integer
sumImp [] = 0
sumImp (h:t)
    | h `mod` 2 == 0    = s
    | otherwise         = s + h
    where s = sumImp t

totalLen :: [String] -> Int
totalLen [] = 0
totalLen (h:t)
    | h!!0 == 'A'   = s + length h
    | otherwise     = s
    where s = totalLen t

-- nrVocale ["sos", "civic", "palton", "desen", "aerisirea"] == 9
nr_vocale :: String -> Int
nr_vocale [] = 0
nr_vocale (h:t)
    | elem h ['a', 'e', 'i', 'o', 'u'] == True  = nr + 1
    | otherwise                                 = nr
    where nr = nr_vocale t
nrVocale :: [String] -> Int
nrVocale [] = 0
nrVocale (h:t)
    | h == reverse h    = nr + nr_vocale h
    | otherwise         = nr
    where nr = nrVocale t

f :: Int -> [Int] -> [Int]
f n [] = []
f n (h:t)
    | h `mod` 2 == 0    = [h, n] ++ t'
    | otherwise         = [h] ++ t'
    where t' = f n t

divizori :: Int -> [Int]
divizori n = [x | x <- [1..n], n `mod` x == 0]

-- listadiv [1,4,6,8] == [[1],[1,2,4],[1,2,3,6],[1,2,4,8]]
listadiv :: [Int] -> [[Int]]
listadiv a = [divizori x | x <- a]

inInterval :: Int -> Int -> [Int] -> [Int]
inInterval a b t = [x | x <- t, elem x [a..b]]

pozitive :: [Int] -> Int
pozitive x = length [i | i <- x, i>0]

-- EXTRAS
removeElement :: Int -> [Int] -> [Int]
removeElement x [] = []
removeElement x (h:t)
  | x == h    = t
  | otherwise = h : removeElement x t

permutari :: [Int] -> [[Int]]
permutari [] = [[]]
permutari list = [ x:perm' | x <- list, perm' <- permutari (removeElement x list) ]

combinari :: [Int] -> Int -> [[Int]]
combinari list 0 = [[]]
combinari [] k = [[]]
combinari list k = [ x:comb' | x <- list, comb' <- combinari [i | i <- (removeElement x list), i > x] (k-1), (length (x:comb') == k)]

aranjamente :: [Int] -> Int -> [[Int]]
aranjamente list 0 = [[]]
aranjamente [] k = [[]]
aranjamente list k = [ x:aran' | x <- list, aran' <- aranjamente (removeElement x list) (k-1) ]




