#!/bin/sh
set -eu
cd "$(dirname "$0")"
version=$(sed -n 's/^VERSION = "\(.*\)"$/\1/p' build.py)
name=qiyas-$version
rm -rf fonts "dist/$name"
python3 build.py
mkdir -p "dist/$name"
cp -r fonts install.py 61-qiyas.conf OFL.txt "dist/$name"
tar --sort=name --owner=0 --group=0 --numeric-owner --mtime=@1766700000 -C dist -cf - "$name" | gzip -9n > "dist/$name.tar.gz"
rm -rf "dist/$name"
sha256sum "dist/$name.tar.gz"
