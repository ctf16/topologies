FROM linuxcontainers/debian-slim

RUN apt-get update && apt-get install -y \
    build-essential curl zlib1g-dev libssl-dev libpam0g-dev \
    libedit-dev libwrap0-dev pkg-config wget ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY sshd_config /etc/ssh/sshd_config
COPY ssh_config /etc/ssh/ssh_config

RUN wget https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/portable/openssh-10.0p1.tar.gz && \
    tar xzf openssh-10.0p1.tar.gz && \
    cd openssh-10.0p1 && \
    ./configure --prefix=/usr --sysconfdir=/etc/ssh --with-ssl-engine && \
    make -j$(nproc) && make install && \
    cd ../ && rm -rf openssh-10.0p1*

RUN mkdir -p /etc/ssh/external_keys

COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

RUN mkdir -p /var/run/sshd && \
    ssh-keygen -A

RUN useradd -r -d /var/run/sshd -s /usr/sbin/nologin sshd

COPY id_rsa.pub /root/.ssh/id_rsa.pub
RUN cat /root/.ssh/id_rsa.pub >> /root/.ssh/authorized_keys && rm /root/.ssh/id_rsa.pub
RUN chmod 600 /root/.ssh/authorized_keys

EXPOSE 22
ENTRYPOINT ["/entrypoint.sh"]

