__version__ = "0.1.10"


import argparse, json, os.path, sys
import jinja2, requests, yaml


def load_spec(location):
    try:
        with open(location, encoding="utf8") as source:
            text = source.read()
    except OSError:
        try:
            text = requests.get(location).content.decode("utf-8-sig")
        except requests.exceptions.MissingSchema:
            sys.exit('Please specify the URL with schema, e.g. "http://"')
        except requests.exceptions.ConnectionError:
            sys.exit("No Swagger file found.")

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        data = yaml.safe_load(text)
    if not isinstance(data, dict):
        sys.exit("Expected a Swagger object in {}".format(location))
    return data


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "-i", "--input",
        default="swagger.json",
        help="path to or URL of the Swagger JSON or YAML file (default: swagger.json)",
        metavar="SWAGGER_LOCATION"
    )

    parser.add_argument(
        "-a", "--additional",
        default=None,
        help="path to or URL of a complementary Swagger JSON or YAML file",
        metavar="SWAGGER_LOCATION"
    )

    parser.add_argument(
        "-o", "--output",
        default="swagger.md",
        help="path to the output Markdown file (default: swagger.md)",
        metavar="OUTPUT"
    )

    parser.add_argument(
        "-t", "--template",
        default=os.path.join(os.path.dirname(__file__), "swagger.md.j2"),
        help="Jinja2 template used for conversion",
        metavar="TEMPLATE"
    )

    parser.add_argument(
        "-v", "--version",
        action="version",
        version="swagger2markdown " + __version__
    )

    args = parser.parse_args()

    print("Parsing Swagger... ", end="")

    swagger_data = load_spec(args.input)
    additional_data = load_spec(args.additional) if args.additional else {}

    swagger_data = {**additional_data, **swagger_data}

    print("Done!")

    print("Parsing the template... ", end="")

    env = jinja2.Environment(extensions=["jinja2.ext.do"])
    template = env.from_string(open(args.template, encoding="utf8").read())

    print("Done!")

    print("Baking Markdown... ", end="")

    with open(args.output, "w", encoding="utf8") as output:
        output.write(template.render(swagger_data=swagger_data))
    print("Done!")

    print("---")

    print("Result: ", args.output)
