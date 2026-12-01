import Data.List (nub)
--import Data.Maybe (fromJust)

type Nume = String
data Prop
  = Var Nume
  | F
  | T
  | Not Prop
  | Prop :|: Prop
  | Prop :&: Prop
  | Prop :->: Prop
  | Prop :<->: Prop
  deriving (Eq, Read)
infixr 2 :|:
infixr 3 :&:

pa :: Prop
pa = (Var "P" :|: Var "Q") :&: (Var "P" :&: Var "Q")

pb :: Prop
pb = (Var "P" :|: Var "Q") :&: (Not (Var "P") :&: Not (Var "Q"))

pc :: Prop
pc = (Var "P" :&: (Var "Q" :|: Var "R")) :&: ((Not (Var "P") :|: Not (Var "Q")) :&: (Not (Var "P") :|: Not (Var "R")))

instance Show Prop where
  show (Var name) = name
  show (Not prop) = "(~" ++ (show prop) ++ ")"
  show (prop1 :|: prop2) = "(" ++ (show prop1) ++ "|" ++ (show prop2) ++ ")"
  show (prop1 :&: prop2) = "(" ++ (show prop1) ++ "&" ++ (show prop2) ++ ")"
  show (prop1 :->: prop2) = "(" ++ (show prop1) ++ "->" ++ (show prop2) ++ ")"
  show (prop1 :<->: prop2) = "(" ++ (show prop1) ++ "<->" ++ (show prop2) ++ ")"

test_ShowProp :: Bool
test_ShowProp =
    show (Not (Var "P") :&: Var "Q") == "((~P)&Q)"

type Env = [(Nume, Bool)]

--impureLookup :: Eq a => a -> [(a,b)] -> b
--impureLookup a = fromJust . lookup a

maybeNot :: Maybe Bool -> Maybe Bool
maybeNot Nothing = Nothing
maybeNot (Just x) = Just (not x)

maybeOr :: Maybe Bool -> Maybe Bool -> Maybe Bool
maybeOr (Just True) _ = Just True
maybeOr _ (Just True) = Just True
maybeOr (Just False) (Just False) = Just False
maybeOr _ _ = Nothing

maybeAnd :: Maybe Bool -> Maybe Bool -> Maybe Bool
maybeAnd (Just False) _ = Just False
maybeAnd _ (Just False) = Just False
maybeAnd (Just True) (Just True) = Just True
maybeAnd _ _ = Nothing

eval :: Prop -> Env -> Maybe Bool
eval (Var name) e = lookup name e
eval T _ = Just True
eval F _ = Just False
eval (Not prop) e = maybeNot (eval prop e)
eval (prop1 :|: prop2) e = (eval prop1 e) `maybeOr` (eval prop2 e)
eval (prop1 :&: prop2) e = (eval prop1 e) `maybeAnd` (eval prop2 e)
eval (prop1 :->: prop2) e = (eval (Not prop1) e) `maybeOr` (eval prop2 e)
eval (prop1 :<->: prop2) e = (eval (prop1 :->: prop2) e) `maybeAnd` (eval (prop2 :->: prop1) e )

test_eval = eval  (Var "P" :|: Var "Q") [("P", True), ("Q", False)] == Just True

variabile :: Prop -> [Nume]
variabile (Var nume) = [nume]
variabile T = []
variabile F = []
variabile (Not prop) = variabile prop
variabile (prop1 :|: prop2) = nub ((variabile prop1) ++ (variabile prop2))
variabile (prop1 :&: prop2) = nub ((variabile prop1) ++ (variabile prop2))
variabile (prop1 :->: prop2) = nub ((variabile prop1) ++ (variabile prop2))
variabile (prop1 :<->: prop2) = nub ((variabile prop1) ++ (variabile prop2))


test_variabile =
  variabile (Not (Var "P") :&: Var "Q") == ["P", "Q"]

allVals :: Int -> [[Bool]]
allVals 0 = [[]]
allVals n = [(x:xs) | x <- [False, True], xs <- allVals (n - 1)]

envs :: [Nume] -> [Env]
envs nume = [zip nume valori | valori <- allVals (length nume)]

test_envs =
    envs ["P", "Q"]
    ==
    [ [ ("P",False)
      , ("Q",False)
      ]
    , [ ("P",False)
      , ("Q",True)
      ]
    , [ ("P",True)
      , ("Q",False)
      ]
    , [ ("P",True)
      , ("Q",True)
      ]
    ]

satisfiabila :: Prop -> Bool
satisfiabila prop = Just True `elem` [eval prop env | env <- (envs (variabile prop))]

test_satisfiabila1 = satisfiabila (Not (Var "P") :&: Var "Q") == True
test_satisfiabila2 = satisfiabila (Not (Var "P") :&: Var "P") == False

valida :: Prop -> Bool
valida prop = not (Just False `elem` [eval prop env | env <- (envs (variabile prop))])

test_valida1 = valida (Not (Var "P") :&: Var "Q") == False
test_valida2 = valida (Not (Var "P") :|: Var "P") == True


echivalenta :: Prop -> Prop -> Bool
echivalenta prop1 prop2 = valida (prop1 :<->: prop2)

test_echivalenta1 =
  True
  ==
  (Var "P" :&: Var "Q") `echivalenta` (Not (Not (Var "P") :|: Not (Var "Q")))
test_echivalenta2 =
  False
  ==
  (Var "P") `echivalenta` (Var "Q")
test_echivalenta3 =
  True
  ==
  (Var "R" :|: Not (Var "R")) `echivalenta` (Var "Q" :|: Not (Var "Q"))