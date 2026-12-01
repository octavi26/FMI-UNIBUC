{-
class Functor f where
fmap : : ( a -> b ) -> f a -> f b
-}
newtype Identity a = Identity a

instance Functor Identity where
    fmap f (Identity a) = Identity (f a)

data Pair a = Pair a a

instance Functor Pair where
    fmap f (Pair a b) = Pair (f a) (f b)

data Constant a b = Constant b

instance Functor (Constant a) where
    fmap f (Constant b) = Constant (f b)

data Two a b = Two a b

instance Functor (Two a) where
    fmap f (Two x y) = Two x (f y)

data Three a b c = Three a b c

instance Functor (Three a b) where
    fmap f (Three x y z) = Three x y (f z)

data Three' a b = Three' a b b

instance Functor (Three' a) where
    fmap f (Three' x y z) = Three' x (f y) (f z)

data Four a b c d = Four a b c d

instance Functor (Four a b c) where
    fmap f (Four x y z t) = Four x y z (f t)

data Four'' a b = Four'' a a a b

instance Functor (Four'' a) where
    fmap f (Four'' x y z t) = Four'' x y z (f t)

data Quant a b = Finance | Desk a | Bloor b

instance Functor (Quant c) where
    fmap f Finance = Finance
    fmap f (Desk x) = Desk x
    fmap f (Bloor x) = Bloor (f x)

--instance Functor (Quant a) where
--    fmap f Finance = Finance
--    fmap f (Desk x) = Finance
--    fmap f (Bloor x) = Finance

data LiftItOut f a = LiftItOut (f a)

instance (Functor constructor) => Functor (LiftItOut constructor) where
    fmap f (LiftItOut x) = LiftItOut (f <$> x)

data Parappa f g a = DaWrappa (f a) (g a)

instance (Functor f, Functor g) => Functor (Parappa f g) where
    fmap f (DaWrappa x y) = DaWrappa (f <$> x) (f <$> y)

data IgnoreOne f g a b = IgnoringSomething (f a) (g b)

instance (Functor f, Functor g) => Functor (IgnoreOne f g a) where
    fmap f (IgnoringSomething x y) = IgnoringSomething x (f <$> y)

data Notorious g o a t = Notorious (g o) (g a) (g t)

instance (Functor g) => Functor (Notorious g o a) where
    fmap f (Notorious x y z) = Notorious x y (f <$> z)

data GoatLord a = NoGoat | OneGoat a | MoreGoats (GoatLord a) (GoatLord a) (GoatLord a)

instance Functor GoatLord where
    fmap f NoGoat = NoGoat
    fmap f (OneGoat x) = OneGoat (f x)
    fmap f (MoreGoats g1 g2 g3) = MoreGoats (f <$> g1) (f <$> g2) (f <$> g3)

data TalkToMe a = Halt | Print String a | Read (String -> a)

instance Functor TalkToMe where
    fmap f Halt = Halt
    fmap f (Print s x) = Print s (f x)
    fmap f (Read rd) = Read (f . rd)