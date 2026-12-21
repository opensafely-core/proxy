#!/bin/sh
set -eu
umask 077

cert_dir=/run/proxy-tls-test
mkdir -p "$cert_dir"
chmod 755 "$cert_dir"
cd "$cert_dir"

make_root() {
    openssl req -quiet -new -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 \
        -noenc -days 3650 -subj "/CN=$1" -addext 'basicConstraints=critical,CA:TRUE' \
        -keyout "$1.key" -out "$1.crt"
}

make_leaf() {
    name=$1
    shift
    openssl req -quiet -new -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 \
        -noenc -days 3650 -subj "/CN=$name.tls-test.invalid" \
        -addext "subjectAltName=DNS:$name.tls-test.invalid" \
        -addext 'basicConstraints=critical,CA:FALSE' \
        -addext 'extendedKeyUsage=serverAuth' \
        -keyout "$name.key" -out "$name.crt" "$@"
}

make_root trusted-ca
make_root untrusted-ca
make_leaf good -CA trusted-ca.crt -CAkey trusted-ca.key
make_leaf self-signed
make_leaf untrusted-root -CA untrusted-ca.crt -CAkey untrusted-ca.key
cat untrusted-ca.crt >> untrusted-root.crt
make_leaf expired -CA trusted-ca.crt -CAkey trusted-ca.key \
    -not_before 20000101000000Z -not_after 20000102000000Z
