"""PasswordHashing: an Adapter over the scrypt key-derivation function.

`hashlib.scrypt` is a procedural API: it takes bytes, numbers and a salt, and returns
bytes. The rest of the application wants to say "store this password" and "is this the
password?" without knowing anything about parameters, salts or encodings. This module is
that Adapter: one small interface (``hash`` and ``verify``) in front of the library, so the
model depends on the interface rather than on the primitive.

The stored string keeps the format the project already uses in ``users.csv``:

    scrypt:<n>:<r>:<p>$<salt>$<hex digest>

so the seeded demo accounts keep working, and a stored value from an older version of the
application still verifies. A value that does not have that shape is simply "not this
password": ``verify`` answers False instead of raising, because a corrupt record must not
break the login page.
"""
import hashlib
import hmac
import secrets

# The parameters the project uses, and the ones written into every new hash. They match the
# hashes already stored in data/users.csv: n = 32768, r = 8, p = 1.
DEFAULT_N = 2 ** 15
DEFAULT_R = 8
DEFAULT_P = 1
SALT_LENGTH = 16

# The character set a salt is drawn from. It keeps the salt text safe inside the
# `$`-separated format without any escaping.
SALT_CHARS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"


class PasswordHasher:
    """The interface the application uses. One implementation, one job."""

    def hash(self, password):
        """Return the stored form of a password."""
        raise NotImplementedError

    def verify(self, password, stored):
        """True when the password matches the stored form."""
        raise NotImplementedError


class ScryptPasswordHasher(PasswordHasher):
    """Adapter: the application's password interface over hashlib.scrypt."""

    def __init__(self, n=DEFAULT_N, r=DEFAULT_R, p=DEFAULT_P, salt_length=SALT_LENGTH):
        self.n, self.r, self.p = n, r, p
        self.salt_length = salt_length

    # ------------------------------------------------------------- writing
    def hash(self, password):
        """Hash a password with a fresh salt, in the stored format."""
        salt = self._salt()
        digest = self._derive(password, salt, self.n, self.r, self.p)
        return f"scrypt:{self.n}:{self.r}:{self.p}${salt}${digest}"

    # ------------------------------------------------------------- reading
    def verify(self, password, stored):
        """True when the password matches. A malformed stored value is not a match."""
        parsed = self._parse(stored)
        if parsed is None:
            return False
        salt, expected, n, r, p = parsed
        actual = self._derive(password, salt, n, r, p)
        return hmac.compare_digest(actual, expected)

    # ------------------------------------------------------------- helpers
    def _salt(self):
        return "".join(secrets.choice(SALT_CHARS) for _ in range(self.salt_length))

    @staticmethod
    def _derive(password, salt, n, r, p):
        """The scrypt digest as hex, with the parameters the stored value names."""
        return hashlib.scrypt(
            (password or "").encode(), salt=salt.encode(), n=n, r=r, p=p,
            maxmem=132 * n * r * p,
        ).hex()

    @staticmethod
    def _parse(stored):
        """(salt, digest, n, r, p) from a stored value, or None when it has another shape."""
        if not isinstance(stored, str):
            return None
        try:
            method, salt, digest = stored.split("$", 2)
            algorithm, *parameters = method.split(":")
            if algorithm != "scrypt" or len(parameters) != 3 or not salt or not digest:
                return None
            n, r, p = (int(value) for value in parameters)
        except (AttributeError, TypeError, ValueError):
            return None
        if n < 2 or r < 1 or p < 1:  # hashlib.scrypt rejects these, and they cannot be real
            return None
        return salt, digest, n, r, p


# The adapter the application uses. Imported by the User model, which then knows only
# `hash` and `verify`.
password_hasher = ScryptPasswordHasher()


def hash_password(password):
    """The stored form of a password."""
    return password_hasher.hash(password)


def verify_password(password, stored):
    """True when the password matches the stored value."""
    return password_hasher.verify(password, stored)
