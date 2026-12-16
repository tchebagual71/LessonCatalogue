STAGED. This is the pack an AI assistant commonly writes when it is not told the
edition and version, or ignores them. It is wrong for Minecraft Java Edition 26.4 in
three ways:

1. pack.mcmeta has a single "pack_format": 48 (right for 1.21). 26.4 is format 129
   and wants "min_format" and "max_format".
2. The folder is data/starter/functions (with an s). That was the name before 1.21.
   26.4 looks in data/starter/function.
3. hello.mcfunction has a slash at the start of every line. Function files must not.

To film it: move the good starter_pack out of the world's datapacks folder, copy this
folder in, rename it to starter_pack, and run /reload. Say on camera that it is staged.
Put the good pack back afterwards. Do not keep both in the folder at once.
