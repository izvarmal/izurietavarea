# izv-relay

Cloudflare Worker that lets izurietavarea.com read the latest post from The Vertical Sidewalk (Substack), which does not allow cross-origin requests.

Based on [Zibri/cloudflare-cors-anywhere](https://github.com/Zibri/cloudflare-cors-anywhere) (MIT, see LICENSE_MIT), locked down to:

- requests from https://izurietavarea.com only (requests with no Origin header are refused);
- the Substack feed and Substack's image hosts only.

Deployed by Cloudflare Workers Builds with root directory `/relay`.
