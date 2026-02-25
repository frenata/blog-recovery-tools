gather url:
	curl 'http://web.archive.org/cdx/search/cdx?url={{url}}*&fl=urlkey,timestamp' > raw/{{url}} ;

targets url:
	cat raw/{{url}} | ug -v '.php|.txt' | ug '\)([\S]+)\s' -o | awk -v URL={{url}} '{print URL substr($1,2,length($1))}' | sort | uniq > targets/{{url}}

wayback url:
	for site in `cat targets/{{url}}`; do echo crawling $site; uv run waybackpack http://$site -d crawl/{{url}} --no-clobber --follow-redirects --delay 20 --to-date 20070101; done

extract url:
	uv run extract.py crawl/{{url}}

count:
	cat down/**/posts/*.md | wc
	ls down/**/posts/*.md | wc -l

sort:
	ls -alhsold down/**/posts/*.md
