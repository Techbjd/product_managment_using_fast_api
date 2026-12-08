import { env } from '../config/env';
import { ApiError, toApiError } from './errors';

/**
 * The only place that talks to the network.
 * Feature API modules call `request` and expose typed functions.
 */
export async function request<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const headers = new Headers(options.headers);
  if (options.body && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  let response: Response;
  try {
    response = await fetch(`${env.apiBaseUrl}${path}`, { ...options, headers });
  } catch {
    throw new ApiError(0, 'network', 'Unable to reach the API. Is the backend running?');
  }

  if (response.status === 204) {
    return undefined as T;
  }

  const text = await response.text();
  let body: unknown = null;
  if (text) {
    try {
      body = JSON.parse(text);
    } catch {
      body = text;
    }
  }

  if (!response.ok) {
    throw toApiError(response.status, body);
  }

  return body as T;
}
