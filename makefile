TestOhHell:
	echo "#!/bin/bash" > TestOhHell
	echo "python3 test_ohhell.py \"\$$@\"" >> TestOhHell
	chmod u+x TestOhHell
