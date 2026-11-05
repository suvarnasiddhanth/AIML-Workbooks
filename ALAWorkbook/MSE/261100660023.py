"""
Implement PAIRSCORE in Python using NumPy and the unittest module as a
function pair_score(X, Z, W). Here X and Z are NumPy arrays, and W is a Python
tuple (A, a, B, b) in which a and b are one-dimensional arrays.
(a) Check that the shapes of the inputs and of the parameters in W are as expected and mutually consistent, raising a ValueError otherwise.
(b) Compute 𝐏 as described in line number 1 of PAIRSCORE.
(c) Compute 𝐑 as described in line number 2 of PAIRSCORE. 
(d) Return the value described in line number 3 of PAIRSCORE.
"""

import unittest

import numpy as np

D_X, D_Z, D_H = 6, 10, 4  # Dimensions given in problem statement


def _as_float64(arr):
    """
    Return passed array as a float64 numpy array.
    
    Input  : Input array of any numeric dtype.
    Output :The given values in float64 datatype.
    
    """
    return np.asarray(arr, dtype=np.float64)

##  PART 1.(A) START
def _check_shapes(X, Z, W):
    """
    Validate shapes of the inputs and parameters.

    Inputs:
        X (np.ndarray): Expected shape (D_X, l_x), l_x >= 1.
        Z (np.ndarray): Expected shape (D_Z, l_z), l_z >= 1.
        W (tuple): Expected (A, a, B, b) with shapes
            (D_H, D_X), (D_H,), (D_H, D_Z), (D_H,).

    Outputs:
        tuple: The extracted parameters (A, a, B, b) from W. 
        This doesn't need to happen in this function if we're considering modularity of code, but it saves me from creating another separate function so I'm doing it anyway.

    Errors handled:
        ValueError: If any type or shape is not as expected or the shapes are mutually inconsistent.
    """
    if not isinstance(W, tuple) or len(W) != 4:
        raise ValueError("W must be a tuple in the form (A, a, B, b)")
    A, a, B, b = W
    for name, arr in (("X", X), ("Z", Z), ("A", A), ("a", a), ("B", B), ("b", b)):
        if not isinstance(arr, np.ndarray):
            raise ValueError(f"{name} must be a NumPy array")
    if X.ndim != 2 or X.shape[0] != D_X or X.shape[1] < 1:
        raise ValueError(f"Got {X.shape} shape for X instead of ({D_X}, l_x)")
    if Z.ndim != 2 or Z.shape[0] != D_Z or Z.shape[1] < 1:
        raise ValueError(f"Got {Z.shape} shape for Z instead of ({D_Z}, l_z)")
    if A.shape != (D_H, D_X):
        raise ValueError(f"Got {A.shape} shape for A instead of ({D_H}, {D_X}); ")
    if a.shape != (D_H,):
        raise ValueError(f"Got {a.shape} shape for a instead of ({D_H},); ")
    if B.shape != (D_H, D_Z):
        raise ValueError(f"Got {B.shape} shape for B instead of ({D_H}, {D_Z}); ")
    if b.shape != (D_H,):
        raise ValueError(f"Got {b.shape} shape for b instead of ({D_H},); ")
    return A, a, B, b
### PART 1.(A) END

def pair_score(X, Z, W):
    """
    Compute the PairScore matrix S.

    Inputs:
        X -> Numpy array of shape (6, l_x).
        Z -> Numpy array of shape (10, l_z); l_z is not always same as l_x.
        W -> Parameters (A, a, B, b) with A (D_H, D_X), a (D_H,),
            B (D_H, D_Z), b (D_H,) (a and b are one-dimensional) all combined into a tuple.

    Returns:
        float64 array S of shape (l_z, l_x) equal to R^T @ P / sqrt(D_H), where P = AX + a 1^T and R = BZ + b 1^T.
    """

    A, a, B, b = _check_shapes(X, Z, W)
    X, Z, A, a, B, b = map(_as_float64, (X, Z, A, a, B, b))

    # (b) P = AX + a 1^T, shape (d_h, l_x); 
    P = A @ X + a[:, None] #a[:, None] first converts a from shape (l_x,) to (l_x,1) then broadcasts it over columns when adding to A @ X

    # (c) R = BZ + b 1^T, shape (d_h, l_z)
    R = B @ Z + b[:, None] #b[:, None] first converts a from shape (l_z,) to (l_z,1) then broadcasts it over columns when adding to B @ Z

    # (d) S = R^T P / sqrt(d_h), shape (l_z, l_x)
    return R.T @ P / np.sqrt(np.float64(D_H))


class TestPairScore(unittest.TestCase):
    """Unit tests for pair_score question (1)."""

    def setUp(self):
        """Create @ with a fixed seed."""
        self.rng = np.random.default_rng(67)
        r = self.rng
        self.W = (r.standard_normal((D_H, D_X)), r.standard_normal(D_H),
                  r.standard_normal((D_H, D_Z)), r.standard_normal(D_H))

    def _xz(self, lx, lz):
        """Return random X (6, lx) and Z (10, lz)."""
        return (self.rng.standard_normal((D_X, lx)),
                self.rng.standard_normal((D_Z, lz)))

    # Check if valueError is thrown if X ndims is wrong
    def test_bad_X_rows(self):
        _, Z = self._xz(2, 2)
        with self.assertRaises(ValueError):
            pair_score(np.zeros((D_X + 1, 2)), Z, self.W)

    # Check if valueError is thrown if Z ndims is wrong
    def test_bad_Z_rows(self):
        X, _ = self._xz(2, 2)
        with self.assertRaises(ValueError):
            pair_score(X, np.zeros((D_Z - 1, 2)), self.W)

    # Check if valueError is thrown if X shape is wrong
    def test_X_not_2d_or_empty(self):
        X, Z = self._xz(2, 2)
        with self.assertRaises(ValueError):
            pair_score(np.zeros(D_X), Z, self.W)
        with self.assertRaises(ValueError):                 #To check if l_x is a valid number i.e. >= 1
            pair_score(np.zeros((D_X, 0)), Z, self.W)

    def test_bad_parameter_shapes(self):
        X, Z = self._xz(2, 2)
        A, a, B, b = self.W
        bad = [(A.T, a, B, b), (A, a[:, None], B, b),
               (A, a, B[:, :-1], b), (A, a, B, b[:-1])]
        for w in bad:
            with self.assertRaises(ValueError):
                pair_score(X, Z, w)

    def test_bad_W_container(self):
        X, Z = self._xz(2, 2)
        with self.assertRaises(ValueError):
            pair_score(X, Z, list(self.W))
        with self.assertRaises(ValueError):
            pair_score(X, Z, self.W[:3])

    # 1.(b) Compute 𝐏 as described in line number 1 of PAIRSCORE.
    def test_P_formula(self):
        A, a, _, _ = self.W
        X, _ = self._xz(4, 3)
        P = A @ X + a[:, None]
        self.assertEqual(P.shape, (D_H, 4))
        for i in range(4):
            self.assertTrue(np.allclose(P[:, i], A @ X[:, i] + a))

    # 1.(c) Compute 𝐑 as described in line number 2 of PAIRSCORE.
    # Solution:
    def test_R_formula(self):
        _, _, B, b = self.W
        _, Z = self._xz(4, 3)
        R = B @ Z + b[:, None]
        self.assertEqual(R.shape, (D_H, 3))
        for j in range(3):
            self.assertTrue(np.allclose(R[:, j], B @ Z[:, j] + b))

    # 1.(d) Return the value described in line number 3 of PAIRSCORE.
    # Solution: 
    def test_output_shape_and_dtype(self):
        X, Z = self._xz(5, 3)
        S = pair_score(X, Z, self.W)
        self.assertEqual(S.shape, (3, 5))
        self.assertEqual(S.dtype, np.float64)

    #Verifying that it works for float values
    def test_integer_inputs_give_float64(self):
        X = np.ones((D_X, 2), dtype=np.int64)
        Z = np.ones((D_Z, 3), dtype=np.int64)
        W = (np.ones((D_H, D_X), dtype=np.int64), np.ones(D_H, dtype=np.int64),
             np.ones((D_H, D_Z), dtype=np.int64), np.ones(D_H, dtype=np.int64))
        S = pair_score(X, Z, W)
        self.assertEqual(S.dtype, np.float64)
        # each entry of P is 6+1=7, of R is 10+1=11 -> 4*7*11/2 = 154
        self.assertTrue(np.allclose(S, 154.0))

class TestPairScoreAnalysis(unittest.TestCase):
    """Tests for the analysis of S (Problem 2(a)) and the bias change (2(b))."""

    def setUp(self):
        """Random float64 data with l_x != l_z (large enough to test rank)."""
        r = np.random.default_rng(1)
        self.lx, self.lz = 9, 8
        self.X = r.standard_normal((D_X, self.lx))
        self.Z = r.standard_normal((D_Z, self.lz))
        self.W = (r.standard_normal((D_H, D_X)), r.standard_normal(D_H),
                  r.standard_normal((D_H, D_Z)), r.standard_normal(D_H))
        self.dou = r.standard_normal(D_H)

    def _P(self, W=None):
        """Return P = AX + a 1^T for the given (or default) parameters."""
        A, a, _, _ = W or self.W
        return A @ self.X + a[:, None]

    # Unit tests for 2.(a)
    def test_a_shape_is_lz_by_lx(self):
        S = pair_score(self.X, self.Z, self.W)
        self.assertEqual(S.shape, (self.lz, self.lx))

    def test_a_entry_lhs_equals_rhs(self):
        """S[j, i] = <r_j, p_i> / sqrt(d_h) for columns r_j of R, p_i of P."""
        A, a, B, b = self.W
        S = pair_score(self.X, self.Z, self.W)
        for j in range(self.lz):
            for i in range(self.lx):
                r_j = B @ self.Z[:, j] + b
                p_i = A @ self.X[:, i] + a
                self.assertAlmostEqual(S[j, i], float(np.dot(r_j, p_i)) / 2.0)

    # Unit tests for 2.(b)
    def _dou_S(self, Z=None, dou=None):
        """Return S(b + dou b) - S(b)."""
        Z = self.Z if Z is None else Z
        dou = self.dou if dou is None else dou
        A, a, B, b = self.W
        S0 = pair_score(self.X, Z, self.W)
        S1 = pair_score(self.X, Z, (A, a, B, b + dou))
        return S1 - S0

    def test_b_add_dou(self):
        """dou S = 1_{l_z} (dou^T P) / sqrt(d_h)."""
        row = (self.dou @ self._P()) / 2.0
        expected = np.ones((self.lz, 1)) * row[None, :]
        self.assertTrue(np.allclose(self._dou_S(), expected))

    def test_b_all_rows_identical(self):
        dS = self._dou_S()
        self.assertEqual(dS.shape, (self.lz, self.lx))
        for j in range(1, self.lz):
            self.assertTrue(np.allclose(dS[j], dS[0]))

    def test_b_zero_dou_no_change(self):
        self.assertTrue(np.allclose(self._dou_S(dou=np.zeros(D_H)), 0.0))

    def test_b_linear_multiplication_in_dou(self):
        self.assertTrue(np.allclose(self._dou_S(dou=3.0 * self.dou),
                                    3.0 * self._dou_S()))


if __name__ == "__main__":
    unittest.main()

