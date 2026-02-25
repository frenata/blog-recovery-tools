# Blog Recovery Extraction Tools

## Steps

 1. `just gather <url>` => finds the URLs of interest given a domain
 2. `just targets` <url> => reformats these results to be full URLs
 3. `just wayback <url>` => pulls the actual content of these results down
 4. `just extract <url>` => extracts out blog posts from the downloaded html into markdown
