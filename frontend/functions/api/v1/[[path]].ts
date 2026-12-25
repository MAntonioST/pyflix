interface Env {
  BFF_API_URL: string;
}

interface PagesContext {
  request: Request;
  env: Env;
}

export const onRequest = async ({ request, env }: PagesContext): Promise<Response> => {
  const target = new URL(request.url);
  const bffOrigin = new URL(env.BFF_API_URL);
  target.protocol = bffOrigin.protocol;
  target.host = bffOrigin.host;

  return fetch(new Request(target, request));
};
