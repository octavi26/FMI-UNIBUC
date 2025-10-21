patrate :: Int -> Int -> Int
patrate x y = x * x + y * y

paritate :: Integer -> String
paritate x = if x `mod` 2 == 0 then "par" else "impar"

factorial :: Integer -> Integer
factorial n
    | n == 1        = 1
    | otherwise     = factorial(n - 1) * n

verif :: Integer -> Integer -> Bool
verif a b
    | a > 2 * b     = True
    | otherwise     = False

maxL :: [Integer] -> Integer
maxL [] = -1
maxL (h : t) = max h (maxL t)

fizzbuzz :: Integer -> String
fizzbuzz n
    | n `mod` 15 == 0    = "FizzBuzz"
    | n `mod` 3 == 0     = "Fizz"
    | n `mod` 5 == 0     = "Buzz"
    | otherwise          = ""

tribonaci :: Integer -> Integer
tribonaci 1 = 1
tribonaci 2 = 1
tribonaci 3 = 2
tribonaci n = tribonaci (n - 1) + tribonaci (n - 2) + tribonaci (n - 3)

binomial :: Integer -> Integer -> Integer
binomial n 0 = 1
binomial 0 k = 0
binomial n k = binomial(n-1) k + binomial(n-1) (k-1)












