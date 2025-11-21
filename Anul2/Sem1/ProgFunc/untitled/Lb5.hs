sumPatr :: [Int] -> Int
sumPatr list = foldl (+) 0 (map (^2) (filter (\x -> x `mod` 2 == 1) list))

allTrue :: [Bool] -> Bool
allTrue list = foldr (&&) True list

allVerifies :: (Int -> Bool) -> [Int] -> Bool
allVerifies verif list = allTrue (map verif list)
--
anyVerifies :: (Int -> Bool) -> [Int] -> Bool
anyVerifies verif list = length (filter verif list) > 1
--
mapFoldr :: (a -> b) -> [a] -> [b]
mapFoldr f = foldr (\x e -> f x : e) []

filterFoldr :: (a -> Bool) -> [a] -> [a]
filterFoldr p = foldr (\x e -> if p x then x : e else e) []

listToInt :: [Integer] -> Integer
listToInt list = foldl (\x y -> x * 10 + y) 0 list
--
rmChar :: Char -> String -> String
rmChar c list = foldr (\x y -> if x == c then y else x : y) [] list
--
rmCharsRec :: String -> String -> String
rmCharsRec [] str = str
rmCharsRec (c:tail) str = rmCharsRec tail (rmChar c str)
--
rmCharsFold :: String -> String -> String
rmCharsFold chars str = foldr rmChar str chars
--
myReverse :: [Int] -> [Int]
myReverse list = foldl (\li x -> x : li) [] list

myElem :: Eq a => a -> [a] -> Bool
myElem a list = foldr (||) False (map (\x -> x == a) list)

myUnzip :: [(a, b)] -> ([a], [b])
myUnzip = foldr (\(x, y) (xs, ys) -> (x:xs, y:ys)) ([], [])

union :: [Int] -> [Int] -> [Int]
union list1 list2 = foldl (\li x -> if elem x list1 then li else li ++ [x]) list1 list2

intersect :: [Int] -> [Int] -> [Int]
intersect list1 list2 = foldl (\li x -> if elem x list1 then li ++ [x] else li) [] list2

permutations :: [Int] -> [[Int]]
permutations list = foldr (\x acc -> concatMap (\ys -> [ take i ys ++ [x] ++ drop i ys | i <- [0..length ys] ]) acc) [[]] list

