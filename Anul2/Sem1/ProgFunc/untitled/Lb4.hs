{-
[ x^2 |x <- [1..10], x `rem` 3 == 2 ]
[ (x,y) | x <- [1..5], y <- [x..(x+2)] ]
[ (x,y) | x <- [1..3], let k = x^2, y <- [1..k] ]
[ x | x <- "Facultatea de Matematica si Informatica", elem x ['A'..'Z'] ]
[ [x..y] | x <- [1..5], y <- [1..5], x < y ]
-}

factori :: Int -> [Int]
factori n = [x | x <- [1..n], n `mod` x == 0]

prim :: Int -> Bool
prim n = (length . factori $ n) == 2

numerePrime :: Int -> [Int]
numerePrime n = [x | x <- [2..n], prim x]

myzip3 :: [a] -> [b] -> [c] -> [(a, b, c)]
myzip3 x y z = let n = min (min (length x) ( length y)) (length z) in [(x!!i, y!!i, z!!i) | i <- [0..n-1]]

firstEl :: [(a, b)] -> [a]
firstEl [] = []
firstEl ((a, b) : t) = [a] ++ firstEl t

sumList :: [[Int]] -> [Int]
sumList list = map sum list

prel2 :: [Int] -> [Int]
prel2 list = map (\x -> (x `mod` 2) * x * 2 + (1 - (x `mod` 2)) * x `div` 2) list

charinstring :: Char -> [String] -> [String]
charinstring c list = filter (c `elem`) list

ex10 :: [Int] -> [Int]
ex10 list = map (^ 2) (filter (\x -> x `mod` 2 == 1) list)

ex11 :: [Int] -> [Int]
ex11 list = map (\(x, y) -> x^2) (filter (\(x, y) -> y `mod` 2 == 1) (zip list [1..(length list) - 1]))

numaiVocale :: [String] -> [String]
numaiVocale list = map (filter (\c -> (c `elem` "aeiouAEIOU"))) list

myMap :: (a -> b) -> [a] -> [b]
myMap _ [] = []
myMap f (h:t) = (f h : myMap f t)

myFilter :: (a -> Bool) -> [a] -> [a]
myFilter _ [] = []
myFilter f (h:t)
    | f h == True   = (h : myFilter f t)
    | f h == False  = myFilter f t

takefinal :: [Char] -> Int -> [Char]
takefinal x n = reverse . take n . reverse $ x

replace :: Char -> String -> Int -> String
replace c str i = let len = length str in (take (i-1) str) ++ [c] ++ (takefinal str (len-i))

step :: Char -> String -> [String]
step p conf = [replace p conf (i+1) | i <- [0..8], conf!!i == '-' ]

iswinning :: Char -> String -> Bool
iswinning p conf
    | conf!!0 == p && conf!!1 == p && conf!!2 == p    = True
    | conf!!3 == p && conf!!4 == p && conf!!5 == p    = True
    | conf!!6 == p && conf!!7 == p && conf!!8 == p    = True
    | conf!!0 == p && conf!!3 == p && conf!!6 == p    = True
    | conf!!1 == p && conf!!4 == p && conf!!7 == p    = True
    | conf!!2 == p && conf!!5 == p && conf!!8 == p    = True
    | conf!!0 == p && conf!!4 == p && conf!!8 == p    = True
    | conf!!2 == p && conf!!4 == p && conf!!6 == p    = True
    | otherwise                                       = False

next :: Char -> [String] ->[String]
next p cs = concat (map (step p) cs)

win :: Char -> [String] -> [String]
win p cs = filter (iswinning p) (next p cs)