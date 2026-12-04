import sys
from collections.abc import Iterator, Sequence

import pytest

from toy_crypto import utils
from toy_crypto.types import Byte


class TestUtils:
    def test_digit_count(self) -> None:
        i_e61 = pow(10, 61)  # because '1e61` does floating point operations
        vectors = [
            (999, 3),
            (1000, 4),
            (1001, 4),
            (i_e61, 62),
            (i_e61 - 1, 61),
            (i_e61 + 1, 62),
            (-999, 3),
            (0, 1),
            (-0, 1),
        ]
        for n, expected in vectors:
            d = utils.digit_count(n)
            assert d == expected

    def test_next_power2(self) -> None:
        vectors: list[tuple[int, int]] = [
            (1, 1), (2, 1),
            (3, 2), (4, 2), (5, 3),
            (7, 3), (8, 3), (9, 4),
            (255, 8), (256, 8), (257, 9),
            (1023, 10), (1024, 10), (1025, 11),
        ]  # fmt: skip
        for n, expected in vectors:
            p = utils.next_power2(n)
            assert p == expected


class TestXor:
    def test_xor(self) -> None:
        vectors = [
            (b"dusk", b"dawn", bytes.fromhex("00 14 04 05")),
            (
                b"Attack at dawn!",
                bytes(10) + bytes.fromhex("00 14 04 05 00"),
                b"Attack at dusk!",
            ),
            (
                bytes(15),
                bytes.fromhex("00 01 02"),
                bytes.fromhex("00 01 02") * 5,
            ),
        ]

        for x, y, pad in vectors:
            r = utils.xor(x, y)
            assert r == pad

    def test_iter(self) -> None:
        pad = bytes.fromhex("00 36 5C")
        p_modulus = len(pad)
        single = list(range(256))
        s_modulus = len(single)
        message: Iterator[Byte] = iter(single * 10)

        iter_xor = utils.Xor(message, pad)

        m_idx = 0
        p_idx = 0
        for b in iter_xor:
            expected = (m_idx % s_modulus) ^ pad[p_idx]
            assert b == expected
            m_idx += 1
            p_idx = (p_idx + 1) % p_modulus

        assert m_idx == s_modulus * 10


class TestRsa29Encoding:
    vectors: Sequence[tuple[str, int]] = [
        ("ITS ALL GREEK TO ME", 9201900011212000718050511002015001305),
        (
            "THE MAGIC WORDS ARE SQUEAMISH OSSIFRAGE",
            200805001301070903002315180419000118050019172105011309190800151919090618010705,
        ),
    ]

    def test_encode(self) -> None:
        for s, n in self.vectors:
            encoded = utils.Rsa129.encode(s)
            assert encoded == n

    def test_decode(self) -> None:
        for s, n in self.vectors:
            decoded = utils.Rsa129.decode(n)
            assert decoded == s


class TestFindZero:
    def test_simple(self) -> None:
        def f(n: int) -> float:
            return 1.5 * n + 20

        zero = utils.find_zero(f)
        expected_zero = -13
        assert zero == expected_zero

    def test_nonlinear(self) -> None:
        def f(n: int) -> float:
            return n**3 - 40

        zero = utils.find_zero(f, initial_step=2)
        expected_zero = 4
        assert zero == expected_zero


class TestMantissa:
    SQRT2 = 1.4142135623730951454746218587388284504413604736328125000

    @pytest.mark.parametrize(
        "input_float,precision,expected",
        [
            (2.0, 32, 0x80000000),
            (2.0, 8, 128),
            (2.0, 7, 64),
            (SQRT2, 32, 0xB504F333),
        ],
    )
    def test_mantissa(
        self, input_float: float, precision: int, expected: int
    ) -> None:
        m = utils.mantissa_to_int(input_float, prec=precision)
        assert m == expected

    @pytest.mark.parametrize(
        "input_float,precision",
        [
            (2.0, 32),
            (0.4, 32),
            (2.0, 7),
            (SQRT2, 53),
        ],
    )
    def test_mantissa_length(self, input_float: float, precision: int) -> None:
        m = utils.mantissa_to_int(input_float, prec=precision)
        assert m.bit_length() == precision


if __name__ == "__main__":
    sys.exit(pytest.main(args=[__file__]))
