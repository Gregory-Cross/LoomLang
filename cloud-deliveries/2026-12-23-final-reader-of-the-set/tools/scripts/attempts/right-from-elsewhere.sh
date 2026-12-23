# seal.py stands in a work tree, is called from another folder, with a relative program and a short commit
D=$G; Q=ref; C=dcb7e11; git -C $G/r config safe.directory "*"
