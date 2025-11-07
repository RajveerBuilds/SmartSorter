import os
import shutil

print("🧠Smart File Sorter")
print("Organize your messy folder automatically by file ty[pe ! 📂✨")

folder_path = input("👉Enter the folder path you want to organize.").strip()

if  not os.path.exists(folder_path):
    print("\n❌Error: That folder does'nt exist. Please check the path and try again.")
    exit()

mode = input("Type 'sort' to organize or 'undo' to revert the last organization: ").strip().lower()
log_file = os.path.join(folder_path, "undo_log.txt")

# Undo Mode

if mode == 'undo':
    if not os.path.exists(log_file):
        print("⚠️No undo log found. Nothing to revert.")
        exit()

    with open(log_file, 'r') as f:
        lines = f.readlines()

    for line in lines:
        src, dst = line.strip().split(' -> ')
        if os.path.exists(dst):
            shutil.move(dst, src)
            print(f"↩️Moved back: {os.path.basename(dst)}")

    os.remove(log_file)
    print("\n🎉Undo Complete! Folder Restored.")
    exit()

# Sorting Mode

file_types = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".tiff"],
    "Documents": [".pdf", ".docx", ".txt", ".xlsx", ".pptx", ".odt"],
    "Videos": [".mp4", ".mov", ".avi", ".mkv", ".flv"],
    "Audio": [".mp3", ".wav", ".aac", ".flac"],
    "Archives": [".zip", ".rar", ".tar", ".gz", ".7z"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".cs", ".rb"]
}

sorted_count = 0
log_entries = []

for filename in os.listdir(folder_path):
    file_path = os.path.join(folder_path, filename)

    # skip directories
    if os.path.isdir(file_path):
        continue

    # split name and extension properly
    _, ext = os.path.splitext(filename)
    ext = ext.lower().strip()

    print(f"🔹 Found: {filename} | Extension: '{ext}'")

    moved = False
    for category, extensions in file_types.items():
        print(f"   ↳ Checking {ext} against {extensions}")
        if ext in extensions:
            category_folder = os.path.join(folder_path, category)
            os.makedirs(category_folder, exist_ok=True)

            dest_path = os.path.join(category_folder, filename)
            shutil.move(file_path, dest_path)
            print(f"✅ Moved: {filename} → {category}/")

            log_entries.append(f"{file_path} -> {dest_path}\n")
            sorted_count += 1
            moved = True
            break  # stop checking once moved

    if not moved:
        others_folder = os.path.join(folder_path, "Others")
        os.makedirs(others_folder, exist_ok=True)
        dest_path = os.path.join(others_folder, filename)
        shutil.move(file_path, dest_path)
        print(f"📦 Moved: {filename} → Others/")
        log_entries.append(f"{file_path} -> {dest_path}\n")
        sorted_count += 1

# Save undo log
with open(log_file, 'w') as f:
    f.writelines(log_entries)

print(f"\n🎉Sorting Complete! {sorted_count} files organized successfully.")
print("🪶 You can run this program again and type 'undo' to restore them.")