export interface ApiErrorPayload {
  error?: {
    code?: string;
    message?: string;
    details?: unknown;
  };
  detail?: string;
}

/** Normalized error thrown by the single HTTP entry point. */
export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly details?: unknown;

  constructor(status: number, code: string, message: string, details?: unknown) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

export function toApiError(status: number, body: unknown): ApiError {
  if (body && typeof body === 'object') {
    const payload = body as ApiErrorPayload;
    if (payload.error?.message) {
      return new ApiError(
        status,
        payload.error.code ?? 'error',
        payload.error.message,
        payload.error.details,
      );
    }
    if (typeof payload.detail === 'string') {
      return new ApiError(status, 'error', payload.detail);
    }
  }
  return new ApiError(status, 'error', `Request failed (${status})`);
}

export function errorMessage(error: unknown): string {
  if (error instanceof ApiError) return error.message;
  if (error instanceof Error) return error.message;
  return 'Something went wrong';
}
