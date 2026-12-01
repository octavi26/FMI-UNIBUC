
--- Monada Writer

newtype WriterL a = Writer { runWriterL :: (a, [String]) }


instance  Monad WriterL where
  return va = Writer (va, [])
  ma >>= k = let (va, log1) = runWriterL ma
                 (vb, log2) = runWriterL (k va)
             in  Writer (vb, log1 ++ log2)


instance  Applicative WriterL where
  pure = return
  mf <*> ma = do
    f <- mf
    a <- ma
    return (f a)

instance  Functor WriterL where
  fmap f ma = pure f <*> ma

tell :: String -> WriterL ()
tell log = Writer ((), [log])

logIncrement :: Int  -> WriterL Int
logIncrement x = do
    tell ("increment:" ++ (show x))
    return (x+1)

logIncrementN :: Int -> Int -> WriterL Int
logIncrementN x n = do
    y <- logIncrement x
    if n == 1 then return y
    else logIncrementN y (n-1)


