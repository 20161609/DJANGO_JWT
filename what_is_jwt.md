# What is JWT?

JWT (JSON Web Token) is a compact, URL-safe way to represent claims between two parties.
In this tiny project we use JWT for:

- **access_token**: short-lived token (60 minutes) for normal API access
- **refresh_token**: longer-lived token (7 days) to issue new access tokens (not implemented here yet)

Both tokens are signed with a secret key (`JWT_KEY`) using the HS256 algorithm.
