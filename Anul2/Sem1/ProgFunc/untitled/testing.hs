import Distribution.Backpack (DefUnitId(unDefUnitId))
f1 :: [Char] -> [Char] -> [Char]
f1 s1 s2 = last [(take n s1) | n <- [0..(max (length s1) (length s2))], (take n s1) == (take n s2)]

f2 :: [Int] -> [Int] -> Maybe Int
f2 l1 l2
    | (length l1) == (length l2)    = Just (foldr (+) 0 (map (\(x, y) -> x^2 * y^2) (zip l1 l2)))
    | otherwise                     = Nothing


data PairInt = P Int Int deriving Show
data MyList = L [PairInt] deriving Show
data Exp = I Int | Add Exp Exp | Mul Exp Exp deriving Show
class MyClass m where
 toExp :: m -> Exp

instance MyClass MyList where
    toExp (L []) = I 1
    toExp (L [(P x y)]) = Add (I x) (I y)
    toExp (L (h:t)) = Mul (toExp (L [h])) (toExp (L t))


ev :: Exp -> Int
ev (I x) = x
ev (Add x y) = (ev x) + (ev y)
ev (Mul x y) = (ev x) * (ev y)

eval :: MyList -> Int
eval = ev . toExp


data Fuel a = Fuel {getFuel :: Integer -> Maybe (Integer, a)}

instance Functor Fuel where
    fmap f (Fuel fc) = Fuel (\x -> do
                                            (y, a) <- (fc x)
                                            return (y, (f a)))

instance Applicative Fuel where
    pure a = Fuel (\x -> Just (x, a))
    (Fuel mf) <*> (Fuel ma) = Fuel (\x ->
                                                    if x <= 0 then Nothing
                                                    else do
                                                         (y, f) <- mf (x-1)
                                                         (z, a) <- ma y
                                                         return (z, (f a)))

instance Monad Fuel where
    return = pure
    (Fuel ma) >>= f = Fuel (\x ->
                                           if x <= 0 then Nothing
                                           else do
                                                (fuel, a) <- ma (x - 1)
                                                getFuel (f a) fuel)

test :: Fuel Int
test = pure 0 >>= pure . (+1) >>= pure . (+1)


f x y = x + y
m1 = [1, 2, 3]
m2 = [8, 10]
rezultat1 = f <$> m1 <*> m2
rezultat2 = do
            x <- m1
            y <- m2
            return (f x y)
