
{- Monada Maybe este definita in GHC.Base

instance Monad Maybe where
  return = Just
  Just va  >>= k   = k va
  Nothing >>= _   = Nothing


instance Applicative Maybe where
  pure = return
  mf <*> ma = do
    f <- mf
    va <- ma
    return (f va)

instance Functor Maybe where
  fmap f ma = pure f <*> ma
-}

pos :: Int -> Bool
pos  x = if (x>=0) then True else False

fct :: Maybe Int ->  Maybe Bool
--fct  mx =  mx  >>= (\x -> Just (pos x))
fct mx = do
    x <- mx
    if pos x then return True
    else return False

addM :: Maybe Int -> Maybe Int -> Maybe Int
addM mx my = do
    x <- mx
    y <- my
    return (x + y)


cartesian_product :: Monad m => m a -> m b -> m (a,b)
--cartesian_product xs ys = xs >>= ( \x -> (ys >>= \y-> return (x,y)))
cartesian_product xs ys = do
    x <- xs
    y <- ys
    return (x, y)

prod :: (t1 -> t2 -> a) -> [t1] -> [t2] -> [a]
--prod f xs ys = [f x y | x <- xs, y<-ys]
prod f xs ys = do
    x <- xs
    y <- ys
    return (f x y)

myGetLine :: IO String
--myGetLine = getChar >>= \x ->
--      if x == '\n' then
--          return []
--      else
--          myGetLine >>= \xs -> return (x:xs)
myGetLine = do
    x <- getChar
    if x == '\n' then return []
    else do
        y <- myGetLine
        return ([x] ++ y)

prelNo noin =  sqrt noin

ioNumber :: IO()
--ioNumber = do
--     noin  <- readLn :: IO Float
--     putStrLn $ "Intrare\n" ++ (show noin)
--     let  noout = prelNo noin
--     putStrLn $ "Iesire"
--     print noout
ioNumber = (readLn::IO Float) >>=
    \x -> putStrLn ("Intrare\n" ++ (show x)) >>
    putStrLn ("Iesire") >>
    print (prelNo x)

data Person = Person { name :: String, age :: Int }

showPersonN :: Person -> String
showPersonN (Person n _) = "NUME: " ++ n
showPersonA :: Person -> String
showPersonA (Person _ a) = "AGE: " ++ (show a)

{-
showPersonN $ Person "ada" 20
"NAME: ada"
showPersonA $ Person "ada" 20
"AGE: 20"
-}

showPerson :: Person -> String
showPerson pers = "(" ++ (showPersonN pers) ++ ", " ++ showPersonA pers ++ ")"

{-
showPerson $ Person "ada" 20
"(NAME: ada, AGE: 20)"
-}


newtype Reader env a = Reader { runReader :: env -> a }


instance Monad (Reader env) where
  return x = Reader (\_ -> x)
  ma >>= k = Reader f
    where f env = let a = runReader ma env
                  in  runReader (k a) env



instance Applicative (Reader env) where
  pure = return
  mf <*> ma = do
    f <- mf
    a <- ma
    return (f a)

instance Functor (Reader env) where
  fmap f ma = pure f <*> ma

mshowPersonN ::  Reader Person String
mshowPersonN = Reader showPersonN
mshowPersonA ::  Reader Person String
mshowPersonA = Reader showPersonA
mshowPerson ::  Reader Person String
mshowPerson = Reader showPerson
{-
runReader mshowPersonN  $ Person "ada" 20
"NAME:ada"
runReader mshowPersonA  $ Person "ada" 20
"AGE:20"
runReader mshowPerson  $ Person "ada" 20
"(NAME:ada,AGE:20)"
-}