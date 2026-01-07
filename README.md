# CLI Sitter

**The code navigation tool **nobody** asked for, but I made anyway.**

![demo](cli_sitter_demo.png)


Does anyone know how to display a local image in markdown? I don't want to set up a webserver for that.

I try the following in markdown, but it doesn't work:

![image]

Are you tired of having to manually walk through the abstrat syntax tree of your code? Do you wake up in a cold sweat wishing you could `cd` into a `for` loop?

Welcome to **CLI Sitter**. It treats your Abstract Syntax Tree (AST) like a file system, because obviously, the best way to understand complex logic is to traverse it one node at a time with a simulated shell.


# Why?

*   **Grep is cool.** But have you ever grepped *inside* a specific function definition without regex-ing the entire file?
*   **It has icons.** We added Nerd Fonts support so you can look at a 󰡱 icon and feel superior to people reading plain text.
*   **Linux philosophy.** Everything is a file. Even the functions in your code file.
* **The truth ?** I'm writing an other tree-sitter tool and this made the experience less dreadful.

##  Installation

This isn't on PyPI because We/I really don't believe in "convenience." Install it directly from the source, like a pioneer. PyPi doesn't need more bloat.

### Using `uv` (The cool kid way)

```bash
uv tool install git+https://github.com/theBestPatate/cli_sitter.git
```
### Using `pip` because you're not fun at parties
```bash
pip install git+https://github.com/theBestPatate/cli_sitter.git
```

## Usage

Pass a source file. Any source file. We support roughly everything Tree-sitter supports, which is more languages than you actually know.

```bash
cli-sitter src/main.py
```

### The "Shell"

Once inside, you are trapped in a REPL. Don't worry, it's easier to exit than Vim.

*   `ls`: List children. Yes, your code has children. You're that old.
*   `cd <path>`: Navigate down the tree. `cd function_definition_0`. You can finally touch grass from your keyboard.
*   `tree`: Show the recursive structure. Pass `-L <number>` to limit depth if your code is spaghetti. I assume it is so by default, it's limited to 2.
*   `cat`? No. Use **`feh code.png`**. We pretend every node has a file named `code.png` that contains the source text. It's a metaphor. Deal with it. Actually,`cat` would also make sense but I cheated on the implementation of grep,sorry.
*   `grep`: **Must** be piped. `ls | grep "factory"`. We/I once again enforced this limitation specifically to annoy you. But really, who uses grep without pipe anyway ?

### Visuals

By default, we assume you are a power user with a patched **Nerd Font** installed. If you see rectangles () instead of cool icons, either:

1.  Install a Nerd Font (Hack, JetBrains Mono, etc). Not to glaze myself, but I have a gist to do it.(For linux users obviously,excluding the nix crowd but I might write a derivation for them at some point.)
2.  Admit defeat and run with:
    ```bash
    cli-sitter my_file.rs --no-nerd-fonts
    ```

## Contributing

Don't. But if you must, please ensure your PR includes at least one unnecessary abstraction layer.

## License

GPL-V2 because I don't belive in non GPL licenses.
