import os
import re
import functools
import pathlib
from markdownify import markdownify as md
import hashlib
import datetime
import typing
import collections
import sys
from bs4 import BeautifulSoup


class Post(typing.NamedTuple):
    title: str
    date: datetime.date
    body: str
    slug: str
    comments: [str]

    def md5(self, type_="post"):
        return hashlib.md5(self.markdown(type_).encode()).hexdigest()

    def markdown(self, type_="post"):
        if type_ == "post":
            return md(f"<h2>{self.title}</h2><p>Published: {self.date}</p>"+self.body)
        elif type_ == "comment":
            return md(self.comments)

    @classmethod
    def make_xml(cls, post):
        date = datetime.datetime.fromisoformat(post.published.text).date()

        try:
            body = " ".join(post.content.contents)
        except TypeError as e:
            print("no content found")
            return None

        title = " ".join(post.title.contents)
        if title.strip() == "":
            title = hashlib.md5(body.encode()).hexdigest()
        slug = "-".join(title.split())

        return cls(title=title, date=date, body=body, slug=slug, comments=[])

    @classmethod
    def make(cls, post, date):
        body = str(post.find(class_="storycontent") or post.find(class_="entry") or post.find("div", "post-content"))
        title_block = (post.find(class_="storytitle") or post.find(class_="title") or post.find("p", class_="post-info") or post.find("h2") or post.find("h3"))

        if body.strip() == "":
            breakpoint()

        try:
            slug_ = title_block.a.attrs.get("href").split("/")[-2]
        except Exception as e:
            print("no title found, skipping")
            return None

        date_match = re.search(r"\d{4}\/\d{2}\/\d{2}", title_block.a.attrs.get("href"))
        if date_match:
            date = datetime.datetime.strptime(date_match[0], "%Y/%m/%d").date()

        try:
            title = " ".join(title_block.a.contents)
        except TypeError as e:
            title = slug_
        except Exception as e:
            breakpoint()
            pass
        if title.strip() == "":
            title = hashlib.md5(body.encode()).hexdigest()

        slug = "-".join(title.lower().split()).replace("/", "-")
        comments_list = post.find(id="commentlist")
        comments = str(comments_list) if comments_list else ""

        return cls(title=title, date=date, body=body, slug=slug, comments=comments)

def extract_posts_xml(file: str) -> [Post]:
    with open(str(file), errors="ignore") as f:
        xml = f.read()

    soup = BeautifulSoup(xml, features="xml")
    return [Post.make_xml(p) for p in soup.find_all("entry")]

def extract_posts(file: str) -> [Post]:
    if file.suffix == ".xml":
        return extract_posts_xml(file)
    try:
        with open(str(file), errors="ignore") as f:
            html = f.read()
    except Exception as e:
        print(e, html_file)
        return []

    soup = BeautifulSoup(html, "html.parser")
    try:
        date = datetime.datetime.strptime(soup.find(id="content").h2.get_text(), "%d %B %Y").date()
    except Exception as e:
        date = None

    return [Post.make(p, date) for p in (soup.find_all(class_="post") or soup.find_all(id="content"))]

def find_html(path):
    if not path.is_dir():
        return [path]
    else:
        return functools.reduce(lambda x, y: x+y, [find_html(p) for p in path.iterdir()], [])


def try_write(path, post, type_):
    out_file = f"down/{path.parts[-1]}/{type_}s/{post.slug}{'-comments' if type_ == 'comment' else ''}.md"
    try:
        with open(out_file, "x") as w:
            w.write(post.markdown(type_))
    except FileExistsError as e:
        with open(out_file, "r") as r:
            existing = r.read()
            if hashlib.md5(existing.encode()).hexdigest() == post.md5(type_):
                pass # pure dupe -- don't bother reporting
            elif len(existing) == len(post.markdown(type_)):
                # print(f"skipping duplicate with same length")
                # NOTE: probably this is just different webarchive links
                pass
            elif len(existing) > len(post.markdown(type_)):
                # print(f"skipping duplicate with less length")
                # NOTE: probably we already captured the later post
                pass
            elif post.title == "":
                print(f"skipping overwriting an empty title")
                # NOTE: ideally this shouldn't happen -- fix title parsing
            elif len(post.markdown(type_)) > len(existing):
                # NOTE: we probably have a more recent version now -- overwrite
                with open(out_file, "w") as w:
                    w.write(post.markdown(type_))
                print(f"overwrote a file {type_}: {post.slug}")
            else:
                breakpoint() # NOTE: diagnose and fix
                print(f"skipped duplicate file {type_}, {post.slug}")
    if post.date:
        created_at = datetime.datetime.combine(post.date, datetime.time.min).timestamp()
        os.utime(out_file, (created_at, created_at))



def main(inp):
    path = pathlib.Path(inp)
    htmls = find_html(path)
    posts = functools.reduce(lambda x,y: x+extract_posts(y), htmls, [])

    for post in [p for p in posts if p]:
        try_write(path, post, "post")
        if post.comments:
            try_write(path, post, "comment")



if __name__ == "__main__":
    main(sys.argv[1])
