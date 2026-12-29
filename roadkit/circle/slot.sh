# slot.sh COMMAND.. : runs a heavy command, at most 3 at a time on this computer (others wait)
cd "$(dirname "$0")/.."; mkdir -p out/slots
while :; do for i in 1 2 3; do if mkdir out/slots/$i 2>/dev/null; then trap "rmdir out/slots/$i 2>/dev/null" EXIT; "$@"; exit $?; fi; done; find out/slots -mindepth 1 -maxdepth 1 -type d -mmin +15 -exec rmdir {} \; 2>/dev/null; sleep 2; done
