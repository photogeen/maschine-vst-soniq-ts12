#!/bin/bash
set -eu
cd "$(dirname "$0")"
python3 params.py
if [[ ${1:-} == mac ]];then
 dir=mac;shift;cc=clang++;ar=ar
else
 dir=engine;cc=./zigcc;ar='zig ar'
fi
mkdir -p target/$dir/bin
export dir cc
printf '%s\n' bridge.cpp upstream/src/{app,duart,esp,otto,ts,m68k}/*.cpp |grep -v harte_format | xargs -P 5 -n1 sh -c 'o=target/$dir/$(basename "$0").o; "$cc" -Iupstream/src -std=c++17 -fPIC -O3 -DNDEBUG -fvisibility=hidden -fno-semantic-interposition -c "$0" -o "$o"'
$ar rcs target/$dir/libsoniqts12.a target/$dir/*.cpp.o
if [[ $dir == mac ]];then
 cargo build --locked --release --example probe --lib
 cp target/release/libsoniqts12.dylib target/mac/bin/
 target/release/examples/probe ./target/mac/bin/libsoniqts12.dylib "$@"
else
 dest="SD/Native Instruments/VST/soniq-TS12.vst3/Contents"
 mkdir -p "$dest/x86_64-linux" "$dest/Resources/roms/"{waves,os}
 export CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_LINKER="$PWD/zigcc"
 cargo build --locked --release --target x86_64-unknown-linux-gnu --lib --example probe
 cp target/x86_64-unknown-linux-gnu/release/libsoniqts12.so "$dest/x86_64-linux/soniq-TS12.so"
fi
