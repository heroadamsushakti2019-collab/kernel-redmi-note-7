from pathlib import Path


guarded = "#if defined(CONFIG_KSU) && !defined(CONFIG_KSU_KPROBES_HOOK)"
replacements = {
    Path("fs/read_write.c"): [
        (
            "#ifdef CONFIG_KSU\nextern bool ksu_vfs_read_hook",
            f"{guarded}\nextern bool ksu_vfs_read_hook",
        ),
        (
            "#ifdef CONFIG_KSU\n\tif (unlikely(ksu_vfs_read_hook))",
            f"{guarded}\n\tif (unlikely(ksu_vfs_read_hook))",
        ),
    ],
    Path("fs/exec.c"): [
        (
            "#ifdef CONFIG_KSU\nextern bool ksu_execveat_hook",
            f"{guarded}\nextern bool ksu_execveat_hook",
        ),
        (
            "#ifdef CONFIG_KSU\n\tif (unlikely(ksu_execveat_hook))",
            f"{guarded}\n\tif (unlikely(ksu_execveat_hook))",
        ),
    ],
    Path("drivers/input/input.c"): [
        (
            "#ifdef CONFIG_KSU\nextern bool ksu_input_hook",
            f"{guarded}\nextern bool ksu_input_hook",
        ),
        (
            "        #ifdef CONFIG_KSU\n\tif (unlikely(ksu_input_hook))",
            f"        {guarded}\n\tif (unlikely(ksu_input_hook))",
        ),
    ],
}

updated_sources = {}
for path, changes in replacements.items():
    source = path.read_text(encoding="utf-8")
    for old, new in changes:
        if source.count(old) != 1:
            raise SystemExit(f"Expected one legacy hook block in {path}")
        source = source.replace(old, new, 1)
    updated_sources[path] = source

for path, source in updated_sources.items():
    path.write_text(source, encoding="utf-8")
    print(f"Guarded legacy KSU hooks in {path}")
