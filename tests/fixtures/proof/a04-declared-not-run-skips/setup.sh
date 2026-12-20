ev_base; mkdir -p src; printf 'GET /screen\nPOST /broadcast\n' > src/api.txt; api_surface 'cat src/api.txt'; ev_commit
rv_ok
