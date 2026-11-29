FROM alpine:3.20

RUN apk add --no-cache openssh \
    && ssh-keygen -A \
    # Faculty account - least privilege: can only forward to app-server:5000
    && adduser -D faculty && echo "faculty:FacultyPass123!" | chpasswd \
    # Guest account - no forwarding at all (used in security tests)
    && (id guest >/dev/null 2>&1 || adduser -D guest) \
    && echo "guest:GuestPass123!" | chpasswd

COPY sshd_config /etc/ssh/sshd_config

EXPOSE 22
CMD ["/usr/sbin/sshd", "-D", "-e"]