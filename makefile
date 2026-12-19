TestCribbage:
	echo "#!/bin/bash" > TestOhHell
	echo "pypy3 test_ohhell.py \"\$$@\"" >> TestOhHell
	chmod u+x TestOhHell
