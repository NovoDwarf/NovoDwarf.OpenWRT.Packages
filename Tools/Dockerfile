FROM alpine:3.24
RUN apk add --no-cache gcc musl-dev openssl curl tar gzip python3
RUN curl -fsSL https://codeload.github.com/openwrt/usign/tar.gz/c4c72b1b07945ee192361dc751291a7c98d6adcd -o /tmp/u.tgz \
 && echo 'd647f4978f56a159fe29c6888fadb1c008d0be52168c3215338f14bc47a3ae25  /tmp/u.tgz' | sha256sum -c - \
 && mkdir /tmp/u && tar xzf /tmp/u.tgz --strip-components=1 -C /tmp/u \
 && cd /tmp/u && gcc -O2 -std=gnu99 ed25519.c edsign.c f25519.c fprime.c sha512.c main.c base64.c -o /usr/bin/usign
WORKDIR /pkg


