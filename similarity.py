import sys
import os
import functools
import pathlib
import tlsh
import collections

prefix = "/var/home/frenata/journal/"

def find(path):
    if not path.is_dir():
        return [path]
    else:
        return functools.reduce(lambda x, y: x+y, [find(p) for p in path.iterdir()], [])

def score(fname):
    if isinstance(fname, str):
        fname = prefix+fname
    else:
        fname = str(fname)
    with open(fname, "rb") as f:
        published = f.read().find(b"Published")
        if published == -1:
            return None
        else:
            f.seek(published+23)
            return tlsh.hash(f.read())

def find_similar_posts(posts):
    hashes = {p:score(p) for p in posts}
    sims = collections.defaultdict(list)

    for post1,hash1 in hashes.items():
        for post2,hash2 in hashes.items():
            diff = tlsh.diff(hash1,hash2)
            if diff < 100:
                sims[post1].append((post2, diff))

    return sims

def cluster_hashes(posts):
    hashes = {p:score(p) for p in posts}
    sims = collections.defaultdict(set)

    for post1,hash1 in hashes.items():
        for post2,hash2 in hashes.items():
            if hash1 in ["TNULL", None] or hash2 in ["TNULL", None]:
                continue
            try:
                diff = tlsh.diff(hash1,hash2)
            except Exception as e:
                breakpoint()
                pass
            if diff < 100:
                sims[hash1].update({post1,post2})
                sims[hash2].update({post1,post2})
            else:
                # print(diff)
                pass

    return list(set(list(frozenset(ss) for ss in sims.values() if len(ss) > 1)))

def interactive_delete(clusters):
    for i, cluster in enumerate(clusters):
        print(f"checking cluster {i} of {len(clusters)}:")
        print(f"{len(cluster)} files to check")
        file_list = list(cluster)
        for j, file in enumerate(file_list):
            print(f"checking {j+1} of {len(file_list)}: {file}")
            with open(str(file)) as f:
                text = f.read()
                print(text)

        print("(s)kip, (k)eep a file number, or (d)elete all")
        command = input()
        if command.startswith("k"):
            keep = int(command[1:])
            for j, file in enumerate(file_list):
                if keep-1 == j:
                    pass
                else:
                    os.remove(file)
        elif command.startswith("s"):
            print("skipping cluster")
        elif command.startswith("d"):
            print("deleting all")
            for _, file in enumerate(file_list):
                os.remove(file)
        else:
            print("unknown command, skipping cluster anyway")

if __name__ == "__main__":
    path = sys.argv[1]
    posts = find(pathlib.Path(path))
    clusters = cluster_hashes(posts)
    interactive_delete(clusters)
