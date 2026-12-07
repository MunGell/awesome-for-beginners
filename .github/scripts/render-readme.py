from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup
import json

DATAFILE = "./data.json"
TEMPLATEPATH = "./.github/"
TEMPLATEFILE = "README-template.j2"
TARGETFILE = "./README.md"

def new_technology_dict(repo_technology):
    return {"link_id": repo_technology.lower(), "entries": []}

# Descriptions may embed one intentional line break as a literal <br>; keep
# that exact token and escape any other angle brackets, so no other markup
# passes through. Every other field is escaped by the environment itself.
def escape_description(text):
    if not isinstance(text, str):
        return text
    parts = [p.replace("<", "&lt;").replace(">", "&gt;") for p in text.split("<br>")]
    return Markup("<br>".join(parts))

technologies = {}

with open(DATAFILE, "r") as datafile:
    data = json.loads(datafile.read())

for technology in data["technologies"]:
    technologies[technology] = {
        "link_id": data["technologies"][technology],
        "entries": [],
    }

for repository in data["repositories"]:
    repo_technologies = repository["technologies"]
    for repo_technology in repo_technologies:
        if not technologies.get(repo_technology, False):
            technologies[repo_technology] = new_technology_dict(repo_technology)
        entry = dict(repository)
        entry["description"] = escape_description(entry["description"])
        technologies[repo_technology]["entries"].append(entry)

env = Environment(loader=FileSystemLoader(TEMPLATEPATH), autoescape=True)
template = env.get_template(TEMPLATEFILE)

categories = []
for key, value in zip(technologies.keys(), technologies.values()):
    categories.append(
        {"title": key, "link_id": value["link_id"], "entries": value["entries"]}
    )

categories = sorted(categories, key=lambda x: x["title"].upper())
category_groups = {"Misc": []}
for category in categories:
    category["entries"] = sorted(category["entries"], key=lambda x: x["name"].upper())
    first_char = category["title"][0].upper()
    if first_char in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        if first_char not in category_groups:
            category_groups[first_char] = []
        category_groups[first_char].append(category)
    else:
        category_groups["Misc"].append(category)

sponsors = data["sponsors"]

output = template.render(category_groups=category_groups, categories=categories, sponsors=sponsors)

open(TARGETFILE, "w").write(output)
