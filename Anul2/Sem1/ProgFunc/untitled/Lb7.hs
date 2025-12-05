data Expr = Const Int -- integer constant
          | Expr :+: Expr -- addition
          | Expr :*: Expr -- multiplication
           deriving Eq

data Operation = Add | Mult deriving (Eq, Show)

data Tree = Lf Int -- leaf
          | Node Operation Tree Tree -- branch
           deriving (Eq, Show)

instance Show Expr where
  show (Const x) = show x
  show (e1 :+: e2) = "(" ++ show e1 ++ " + "++ show e2 ++ ")"
  show (e1 :*: e2) = "(" ++ show e1 ++ " * "++ show e2 ++ ")"

evalExp :: Expr -> Int
evalExp (Const a) = a
evalExp (expr1 :+: expr2) = (evalExp expr1) + (evalExp expr2)
evalExp (expr1 :*: expr2) = (evalExp expr1) * (evalExp expr2)

evalArb :: Tree -> Int
evalArb (Lf a) = a
evalArb (Node Add tree1 tree2) = (evalArb tree1) + (evalArb tree2)
evalArb (Node Mult tree1 tree2) = (evalArb tree1) * (evalArb tree2)

expToArb :: Expr -> Tree
expToArb (Const a) = (Lf a)
expToArb (expr1 :+: expr2) = (Node Add (expToArb expr1) (expToArb expr2))
expToArb (expr1 :*: expr2) = (Node Mult (expToArb expr1) (expToArb expr2))

data IntSearchTree value
  = Empty
  | BNode
      (IntSearchTree value)     -- elemente cu cheia mai mica
      Int                       -- cheia elementului
      (Maybe value)             -- valoarea elementului
      (IntSearchTree value)     -- elemente cu cheia mai mare

lookup' :: Int -> IntSearchTree value -> Maybe value
lookup' _ Empty = Nothing
lookup' x (BNode treeLeft a val treeRight)
    | x == a    = val
    | x < a     = lookup' x treeLeft
    | x > a     = lookup' x treeRight

keys ::  IntSearchTree value -> [Int]
keys Empty = []
keys (BNode treeLeft key _ treeRight) = (keys treeLeft) ++ [key] ++ (keys treeRight)

values :: IntSearchTree value -> [value]
values Empty = []
values (BNode treeLeft _ Nothing treeRight) = (values treeLeft) ++ (values treeRight)
values (BNode treeLeft _ (Just val) treeRight) = (values treeLeft) ++ [val] ++ (values treeRight)

insert :: (Int, value) -> IntSearchTree value -> IntSearchTree value
insert (x, val) Empty = (BNode Empty x (Just val) Empty)
insert (x, val) (BNode treeLeft a valu treeRight)
    | x <= a    = (BNode (insert (x, val) treeLeft) a  valu treeRight)
    | x > a     = (BNode treeLeft a valu (insert (x, val) treeRight))

delete :: Int -> IntSearchTree value -> IntSearchTree value
delete x Empty = Empty
delete x (BNode treeLeft a val treeRight)
    | x == a    = (BNode treeLeft a Nothing treeRight)
    | x < a     = (BNode (delete x treeLeft) a val treeRight)
    | x > a     = (BNode treeLeft a val (delete x treeRight))

maybeValues :: IntSearchTree value -> [Maybe value]
maybeValues Empty = []
maybeValues (BNode treeLeft _ val treeRight) = (maybeValues treeLeft) ++ [val] ++ (maybeValues treeRight)

toList :: IntSearchTree value -> [(Int, value)]
toList tree = [(key, val) | (key, Just val) <- (zip (keys tree) (maybeValues tree))]

fromList :: [(Int, value)] -> IntSearchTree value
fromList = foldr insert Empty

printTree :: IntSearchTree value -> String
printTree Empty = ""
printTree (BNode Empty x _ Empty) = show x
printTree (BNode treeLeft x _ Empty) = "(" ++ (printTree treeLeft) ++ ")" ++ (show x)
printTree (BNode Empty x _ treeRight) = (show x) ++ "(" ++ (printTree treeRight) ++ ")"
printTree (BNode treeLeft x _ treeRight) = "(" ++ (printTree treeLeft) ++ ")" ++ (show x) ++ "(" ++ (printTree treeRight) ++ ")"


nrNoduri :: IntSearchTree value -> Int
nrNoduri tree = length . keys $ tree

isBalanced :: IntSearchTree value -> Bool
isBalanced Empty = True
isBalanced (BNode treeLeft _ _ treeRight) = (isBalanced treeLeft) &&
                                            (isBalanced treeRight) &&
                                            ((abs (nrNoduri treeLeft) - (nrNoduri treeRight)) <= 1)

removeElement :: Eq a => a -> [a] -> [a]
removeElement x [] = []
removeElement x (h:t)
  | x == h    = t
  | otherwise = h : removeElement x t

permutari :: Eq a => [a] -> [[a]]
permutari [] = [[]]
permutari list = [ x:perm' | x <- list, perm' <- permutari (removeElement x list) ]

balance :: Eq value => IntSearchTree value -> IntSearchTree value
balance tree = fromList ([list | list <- (permutari (toList tree)), isBalanced . fromList $ list]!!0)

