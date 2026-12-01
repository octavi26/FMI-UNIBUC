{-
class Functor f where
     fmap :: (a -> b) -> f a -> f b
class Functor f => Applicative f where
    pure :: a -> f a
    (<*>) :: f (a -> b) -> f a -> f b

Just length <*> Just "world"

Just (++" world") <*> Just "hello,"
pure (+) <*> Just 3 <*> Just 5
pure (+) <*> Just 3 <*> Nothing
(++) <$> ["ha","heh"] <*> ["?","!"]
-}
data List a = Nil
            | Cons a (List a)
        deriving (Eq, Show)

extent :: List a -> List a -> List a
extent Nil list = list
extent (Cons elem rest) list = Cons elem (extent rest list)

instance Functor List where
    fmap f Nil = Nil
    fmap f (Cons a rest) = Cons (f a) (fmap f rest)
instance Applicative List where
    pure a = Cons a Nil
    (<*>) Nil _ = Nil
    (<*>) _ Nil = Nil
    (<*>) (Cons f rest_f) list_a = extent (f <$> list_a) (rest_f <*> list_a)

f = Cons (+1) (Cons (*2) Nil)
v = Cons 1 (Cons 2 Nil)
test1 = (f <*> v) == Cons 2 (Cons 3 (Cons 2 (Cons 4 Nil)))

data Dog = Dog {
        name :: String
        , age :: Int
        , weight :: Int
        } deriving (Eq, Show)

noEmpty :: String -> Maybe String
noEmpty "" = Nothing
noEmpty str = Just str

noNegative :: Int -> Maybe Int
noNegative x
    | x >= 0    = Just x
    | x <  0    = Nothing

test21 = noEmpty "abc" == Just "abc"
test22 = noNegative (-5) == Nothing
test23 = noNegative 5 == Just 5

dogFromString :: String -> Int -> Int -> Maybe Dog
--dogFromString str a b
--    | noEmpty str == Nothing    = Nothing
--    | noNegative a == Nothing   = Nothing
--    | noNegative b == Nothing   = Nothing
--    | otherwise                 = Just (Dog str a b)
dogFromString str a b = Dog <$> (noEmpty str) <*> (noNegative a) <*> (noNegative b)

test24 = dogFromString "Toto" 5 11 == Just (Dog {name = "Toto", age = 5, weight = 11})

newtype Name = Name String deriving (Eq, Show)
newtype Address = Address String deriving (Eq, Show)

data Person = Person Name Address
    deriving (Eq, Show)

validateLength :: Int -> String -> Maybe String
validateLength n str
    | n < (length str)  = Nothing
    | otherwise         = Just str

test31 = validateLength 5 "abc" == Just "abc"
mkName :: String -> Maybe Name
mkName str = Name <$> (validateLength 25 str)

mkAddress :: String -> Maybe Address
mkAddress str = Address <$> (validateLength 100 str)

test32 = mkName "Popescu" ==  Just (Name "Popescu")
test33 = mkAddress "Str Academiei" ==  Just (Address "Str Academiei")

mkPerson :: String -> String -> Maybe Person
mkPerson name adr = Person <$> (mkName name) <*> (mkAddress adr)

test34 = mkPerson "Popescu" "Str Academiei" == Just (Person (Name "Popescu") (Address "Str Academiei"))