class Collection c where
  empty :: c key value
  singleton :: key -> value -> c key value
  insert
      :: Ord key
      => key -> value -> c key value -> c key value
  clookup :: Ord key => key -> c key value -> Maybe value
  delete :: Ord key => key -> c key value -> c key value
  keys :: c key value -> [key]
  keys ceva = map (\(x, y) -> x) (toList ceva)
  values :: c key value -> [value]
  values ceva = map (\(x, y) -> y) (toList ceva)
  toList :: c key value -> [(key, value)]
  fromList :: Ord key => [(key,value)] -> c key value
  fromList [] = empty
  fromList ((k,v):xs) = insert k v (fromList xs)

newtype PairList k v
  = PairList { getPairList :: [(k, v)] }

instance Collection PairList where
    empty = PairList []
    singleton k v = PairList [(k, v)]
    insert k v (PairList list) = PairList (list ++ [(k, v)])
    clookup k (PairList []) = Nothing
    clookup k (PairList ((k2, v):xs))
        | k == k2   = Just v
        | otherwise = clookup k (PairList xs)
    delete k (PairList list) = (PairList (filter (\(x, y) -> x /= k) list))
    toList (PairList list) = list

data SearchTree key value
  = Empty
  | BNode
      (SearchTree key value) -- elemente cu cheia mai mica
      key                    -- cheia elementului
      (Maybe value)          -- valoarea elementului
      (SearchTree key value) -- elemente cu cheia mai mare

instance Collection SearchTree where
    empty = Empty
    singleton k v = (BNode Empty k (Just v) Empty)
    insert k v Empty = (BNode Empty k (Just v) Empty)
    insert k v (BNode treeLeft x val treeRight)
        | k <= x    = (BNode (insert k v treeLeft) x  val treeRight)
        | otherwise = (BNode treeLeft x val (insert k v treeRight))
    clookup _ Empty = Nothing
    clookup k (BNode treeLeft a val treeRight)
        | k == a    = val
        | k < a     = clookup k treeLeft
        | k > a     = clookup k treeRight
    delete k Empty = Empty
    delete k (BNode treeLeft a val treeRight)
        | k == a    = (BNode treeLeft a Nothing treeRight)
        | k < a     = (BNode (delete k treeLeft) a val treeRight)
        | k > a     = (BNode treeLeft a val (delete k treeRight))
    toList Empty = []
    toList (BNode treeLeft k (Just v) treeRight) = (toList treeLeft) ++ [(k, v)] ++ (toList treeRight)
    toList (BNode treeLeft _ Nothing treeRight) = (toList treeLeft) ++ (toList treeRight)

data Punct = Pt [Int]

data Arb = Vid | F Int | N Arb Arb
          deriving Show

class ToFromArb a where
    toArb :: a -> Arb
    fromArb :: Arb -> a

instance Show Punct where
    show (Pt list) = "(" ++ afis list ++ ")"
      where
        afis [] = ""
        afis [x] = show x
        afis (x:xs) = show x ++ ", " ++ afis xs

instance ToFromArb Punct where
    toArb :: Punct -> Arb
    toArb (Pt []) = Vid
    toArb (Pt (x:xs)) = (N (F x) (toArb (Pt xs)))
    fromArb :: Arb -> Punct
    fromArb Vid = (Pt [])
    fromArb (F x) = (Pt [x])
    fromArb (N a1 a2) = (Pt (l1 ++ l2)) where
        (Pt l1) = (fromArb a1)
        (Pt l2) = (fromArb a2)

-- Pt [1,2,3]
-- (1, 2, 3)

-- Pt []
-- ()

-- toArb (Pt [1,2,3])
-- N (F 1) (N (F 2) (N (F 3) Vid))
-- fromArb $ N (F 1) (N (F 2) (N (F 3) Vid)) :: Punct
--  (1,2,3)
data Geo a = Square a | Rectangle a a | Circle a
    deriving Show

class GeoOps g where
  perimeter :: (Floating a) => g a -> a
  area :: (Floating a) =>  g a -> a

instance GeoOps Geo where
    perimeter :: (Floating a) => Geo a -> a
    perimeter (Square x) = 4 * x
    perimeter (Rectangle x y) = 2 * x + 2 * y
    perimeter (Circle x) = 2 * (pi) * x
    area :: (Floating a) => Geo a -> a
    area (Square x) = x * x
    area (Rectangle x y) = x * y
    area (Circle x) = (pi) * x * x


instance (Eq a, Floating a) => Eq (Geo a) where
    g1 == g2 = ((perimeter g1) == (perimeter g2))