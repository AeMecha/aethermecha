#!/bin/bash
set -eu
e=/mnt/MECHA/Applications/UnrealEngine-5.8/Engine
sdk=$(find "$e/Extras/ThirdPartyNotUE/SDKs/HostLinux" -path '*/x86_64-unknown-linux-gnu/bin/clang++' -print -quit | sed 's@/bin/clang++$@@')
abc="$e/Source/ThirdParty/Alembic/Deploy/alembic-1.8.9"
im="$e/Source/ThirdParty/Imath/Deploy/Imath-3.2.2"
"$sdk/bin/clang++" -std=c++17 -stdlib=libc++ -I"$abc/include" -I"$im/include" -I"$im/include/Imath" "$1" "$abc"/Unix/x86_64-unknown-linux-gnu/lib/libAlembic.a "$im"/Unix/x86_64-unknown-linux-gnu/lib/libImath-3_2.a -L"$sdk/lib64" "$sdk/lib64/libc++.a" "$sdk/lib64/libc++abi.a" -lpthread -ldl -o "$2"
