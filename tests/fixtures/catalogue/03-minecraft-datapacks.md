# Fixture Minecraft track (used only by tests/test_verify.py)

**Version pin: Minecraft Java Edition 26.4. Datapack pack format 129.**

## fixmc-01: Hello Function

### The code

**File: `datapacks/kidcode_pack/pack.mcmeta`**

```json
{
  "pack": {
    "description": "KidCode pack",
    "min_format": 129,
    "max_format": 129
  }
}
```

**File: `datapacks/kidcode_pack/data/kidcode/function/hello.mcfunction`**

```mcfunction
say Hello from a function!
give @s minecraft:cookie 5
```

### Ask Sprocket
Type this with your grown-up, on their account:

> I am using Minecraft Java Edition 26.4. Please write a function file that says hello and gives me five cookies. Explain each line.

### Sprocket Slip
Sprocket writes:

```json
{
  "pack": {
    "description": "KidCode pack",
    "pack_format": 48
  }
}
```
