# Place a deployment-supplied embed

First inspect the actual **public** embed snippet for the intended bot and environment. Preserve the host, attributes, ordering and options that Gnani supplies for that deployment. The [config response](https://docs.gnani.ai/Platform/Get_Chat_SDK_Config.md) and [update schema](https://docs.gnani.ai/Platform/Update_Chat_SDK_Config.md) document server-side management. Neither establishes what JavaScript a browser should execute.

| Site | Placement when the supplied snippet is a script | Verify |
| --- | --- | --- |
| Plain HTML/JavaScript | Insert the supplied public markup into the host page at the location it specifies. Keep any required container before the loader. | On the authorized origin, confirm the resource loads, one launcher appears and its first public request succeeds. |
| React | Mount once in the document shell, or install the verified loader in an effect if the vendor snippet requires a DOM node. Preserve required data attributes. | Exercise Strict Mode and client navigation. Use a documented teardown method if supplied. Do not invent a global destroy/init call. |
| Next.js | Use the document layout for a site-wide public snippet. If it is a simple external script compatible with Next's Script component, use the exact supplied URL and attributes. Keep DOM-dependent initialization on the client. | Hard-refresh and navigate between routes. Inspect the browser bundle and requests for secrets. |

For a plain HTML page, place the supplied markup as directed. This optional preflight shows the origin the browser will actually send. Compare it with `allowedOrigins` on the server.

```html
<output id="widget-origin"></output>
<script type="module">
  document.querySelector("#widget-origin").textContent = window.location.origin;
</script>
```

When the deployment supplies a plain external script with no extra attributes, pass its reviewed public asset URL into this Next.js layout fragment.

```jsx
import Script from "next/script";
export function HostedWidget({ publicLoaderUrl }) {
  return <Script id="gnani-widget" src={publicLoaderUrl} strategy="afterInteractive" />;
}
```

For a React-only site with a static HTML shell, the same plain HTML placement works without a lifecycle hook. Never source a script URL from an untrusted visitor or place `x-api-key` in client code. If a browser request fails, check the exact origin (scheme, host and port), `enabled`, CSP, bot ID and deployment environment. A successful server read does not verify that a browser embed works.
