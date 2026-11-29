# Manual Tests: Faculty VPN (T-09, T-10)

These two require an interactive SSH session and are performed manually
(automating them is possible but adds unnecessary complexity for a
college project — document them via screenshot instead).

## T-09: Faculty -> app-server (teaching application) = ALLOWED

```bash
ssh -L 5001:app-server:5000 faculty@localhost -p 2222
# password: FacultyPass123!
# In a second terminal, once the tunnel is up:
curl http://localhost:5001/api/course
```
Expected: HTTP 200 with course data — the SSH tunnel to app-server succeeds
because `PermitOpen app-server:5000` explicitly allows it for the `faculty`
user (see `source/faculty-vpn/sshd_config`).

## T-10: Faculty -> database = BLOCKED

```bash
ssh -L 5432:database:5432 faculty@localhost -p 2222
# password: FacultyPass123!
```
Expected: the SSH client itself refuses to open the tunnel
(`channel 2: open failed: administratively prohibited: open failed`)
because `database:5432` is not in the `faculty` user's `PermitOpen` list.
This is a **server-enforced** denial, not a client-side choice — capture
this exact error message as evidence.

## Guest account (comparison)

```bash
ssh guest@localhost -p 2222
# password: GuestPass123!
# Then try:
ssh -L 5001:app-server:5000 guest@localhost -p 2222
```
Expected: forwarding fails entirely for `guest` (`AllowTcpForwarding no`),
demonstrating that VPN access alone does not imply any network reachability
— every identity's access is scoped individually (least privilege).

> Security note: these are lab-only demo passwords for a local,
> non-Internet-exposed container. Never reuse these credentials outside
> this assignment, and mention in your document that a production system
> would use SSH key-based auth and a real VPN protocol (IPsec/WireGuard),
> not password-based SSH.
