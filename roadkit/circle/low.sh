# low.sh : lowest priority for this script and everything it starts, so that a build never slows down a game or other work on the same computer.  Use: . circle/low.sh
read -r W_ < /proc/$BASHPID/winpid 2>/dev/null && powershell -NoProfile -Command "(Get-Process -Id $W_).PriorityClass='Idle'" >/dev/null 2>&1
