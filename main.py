import cmd
from dataclasses import dataclass

class MissingArgumentError(Exception):
    pass

class Node:
    def __init__(self, name: str, is_dir: bool) -> None:
        self.name = name
        self.is_dir = is_dir

        self.parent: None | Node = None
        self.children: None | dict[str, Node] = {} if is_dir else None
        self.content: None | str = "" if not is_dir else None

class FileSystem:
    def __init__(self) -> None:
        self.root = Node("/", True)
        self.current_dir = self.root

    def resolve(self, path) -> Node:
        if path.startswith("/"):
            node = self.root
        else:
            node = self.current_dir
        
        parts = path.split("/")
        
        for p in parts:
            if p == "" or p == ".":
                continue
        
            if p == "..":
                if node.parent is not None:
                    node = node.parent
        
                continue
        
            if not node.is_dir or node.children is None:
                raise NotADirectoryError(p)
        
            if p not in node.children:
                raise FileNotFoundError(p)
        
            node = node.children[p]
        
        return node

class MiniShell(cmd.Cmd):
    prompt = "root@kitten:~$ "

    def __init__(self):
        super().__init__()
        self.fs = FileSystem()

    def do_ls(self, arg: str = "."):
        node = self.fs.resolve(arg)

        if not node.is_dir or node.children is None:
            raise NotADirectoryError(arg)

        children = list(node.children.keys())
        for c in children:
            print(c)

    def do_pwd(self, arg):
        path: list[str] = []
        node = self.fs.current_dir

        while node.parent is not None:
            path.append(node.name)
            node = node.parent

        print("/" + "/".join(reversed(path)))

    def do_cd(self, arg: str):
        if arg == "":
            raise MissingArgumentError("cd: missing argument")

        node = self.fs.resolve(arg)

        if not node.is_dir:
            raise NotADirectoryError(arg)

        self.fs.current_dir = node

    def do_mkdir(self, arg: str):
        if "/" in arg or arg in ("", ".", ".."):
            raise ValueError("Invalid directory name")

        if self.fs.current_dir.children is None:
            raise NotADirectoryError()

        if arg in self.fs.current_dir.children:
            raise FileExistsError(arg)

        node = Node(arg, True)
        node.parent = self.fs.current_dir

        self.fs.current_dir.children[arg] = node

    def do_touch(self, arg: str):
        if arg == "":
            raise MissingArgumentError("touch: missing operand")
        
        names = arg.split(" ")

        if self.fs.current_dir.children is None:
            raise NotADirectoryError()

        for name in names:
            if name in self.fs.current_dir.children:
                continue

            node = Node(name, False)
            node.parent = self.fs.current_dir

            self.fs.current_dir.children[name] = node

    def do_cat(self, arg: str):
        if arg == "":
            raise MissingArgumentError("cat: missing operand")

        node = self.fs.resolve(arg)

        if node.is_dir:
            raise IsADirectoryError(arg)

        print(node.content)

    def do_exit(self, arg):
        return True

if __name__ == "__main__":
    MiniShell().cmdloop()