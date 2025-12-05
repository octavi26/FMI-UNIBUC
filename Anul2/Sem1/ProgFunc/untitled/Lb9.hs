import Distribution.SPDX (LicenseId(AGPL_3_0_only, AFL_2_0))

data Tree = Empty  -- arbore vid
   | Node Int Tree Tree Tree -- arbore cu valoare de tip Int in radacina si 3 fii

class ArbInfo t where
  level :: t -> Int -- intoarce inaltimea arborelui; pt un arbore vid
                      -- se considera ca are inaltimea 0
  sumval :: t -> Int -- intoarce suma valorilor din arbore
  nrFrunze :: t -> Int -- intoarce nr de frunze al arborelui

instance ArbInfo Tree where
    level :: Tree -> Int
    level Empty = 0
    level (Node _ t1 t2 t3) = max (max (level t1) (level t2)) (level t3) + 1
    sumval :: Tree -> Int
    sumval Empty = 0
    sumval (Node x t1 t2 t3) = x + (sumval t1) + (sumval t2) + (sumval t3)
    nrFrunze :: Tree -> Int
    nrFrunze Empty = 0
    nrFrunze (Node _ Empty Empty Empty) = 1
    nrFrunze (Node _ t1 t2 t3) = (nrFrunze t1) + (nrFrunze t2) + (nrFrunze t3)


class Scalar a where
  zero :: a
  one :: a
  adds :: a -> a -> a
  mult :: a -> a -> a
  negates :: a -> a
  recips :: a -> a

instance Scalar Float where
  zero = 0
  one = 1
  adds = (+)
  mult = (*)
  negates x = -x
  recips x = 1 / x


class (Scalar a) => Vector v a where
  zerov :: v a
  onev :: v a
  addv :: v a -> v a -> v a -- adunare vector
  smult :: a -> v a -> v a  -- inmultire cu scalare
  negatev :: v a -> v a -- negare vector

data Vec2 a = Vec2 a a
instance (Scalar a) => Vector Vec2 a where
    zerov = (Vec2 zero zero)
    onev = (Vec2 one zero)
    addv (Vec2 a b) (Vec2 x y) = (Vec2 (adds a x) (adds b y))
    smult alpha (Vec2 x y) = (Vec2 (mult alpha x) (mult alpha y))
    negatev (Vec2 x y) = (Vec2 (negates x) (negates y))
    
data Vec3 a = Vec3 a a a
instance (Scalar a) => Vector Vec3 a where
    zerov = (Vec3 zero zero zero)
    onev = (Vec3 one zero zero)
    addv (Vec3 a b c) (Vec3 x y z) = (Vec3 (adds a x) (adds b y) (adds c z))
    smult alpha (Vec3 x y z) = (Vec3 (mult alpha x) (mult alpha y) (mult alpha z))
    negatev (Vec3 x y z) = (Vec3 (negates x) (negates y) (negates z))