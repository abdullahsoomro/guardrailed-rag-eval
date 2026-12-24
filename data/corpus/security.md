# Security engineering fundamentals

## security:password-storage | Password storage
Passwords should be stored using a dedicated password hashing function such as Argon2id with a unique random salt for each password. A salt prevents reusable precomputed lookup tables but does not need to be secret.

## security:transport | HTTPS and TLS
HTTPS protects HTTP traffic in transit using TLS, which provides encryption, integrity, and server authentication when certificates are correctly validated. HTTPS does not guarantee that a website is trustworthy.

## security:access | Least privilege
Least privilege grants an identity only the permissions required to perform its assigned task. Regular permission reviews and short-lived credentials help maintain least privilege.

## security:mfa | Multi-factor authentication
Multi-factor authentication requires evidence from distinct factor categories, such as something you know and something you possess. Two passwords are not two distinct factors.

## security:injection | SQL injection prevention
Parameterized database queries separate SQL code from user-supplied values to reduce SQL injection risk. Input validation is complementary, not a substitute for parameterization.

## security:xss | Cross-site scripting prevention
Context-appropriate output encoding helps prevent cross-site scripting by treating untrusted data as text rather than executable markup. Content Security Policy provides an additional layer of protection.

## security:csrf | Cross-site request forgery prevention
A CSRF token binds a state-changing request to the intended session and helps distinguish legitimate submissions from forged cross-site requests. SameSite cookies provide complementary protection.

## security:secrets | Secrets management
API keys and other secrets should be stored in a secret manager or server-side environment variables, never in public source code or browser bundles. Rotate exposed secrets immediately.

## security:hashing | Cryptographic hashes
A cryptographic hash maps an input to a fixed-length digest and is designed to resist finding a preimage or collision. Hashing is not reversible encryption.

## security:backups | Backup recovery
The 3-2-1 backup guideline calls for three copies of data, on two types of media, with one copy off-site. Regular restore testing checks whether backups actually support recovery.

## security:logging | Privacy-conscious logging
Security logs should record relevant event metadata while avoiding passwords, access tokens, and unnecessary personal information. Access controls and retention limits reduce logging risk.

## security:updates | Dependency security
Dependency pinning records specific versions for reproducible builds; vulnerability scanning and timely updates are still necessary because pinned versions can become insecure.
