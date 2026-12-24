import { ApiError } from "../api/client.js";

/**
 * Turns a raw error into a message + an actionable hint, plus a retry
 * button. Never just prints the raw string with nothing the user can do
 * about it.
 */
function hintFor(err) {
  if (err instanceof ApiError) {
    if (err.status === 503) {
      return "The AI service is temporarily unavailable. Wait a minute, then try again.";
    }
    if (err.status === 400) {
      return "The request was rejected - check the question and document selection, then try again.";
    }
    return "The backend returned an error. Try again, or wait a moment and try again.";
  }
  return "Couldn't reach the server. It may still be waking up, so try again in a minute.";
}

export default function ErrorState({ error, onRetry }) {
  return (
    <div className="error-state">
      <div className="error-state-message">{error.message}</div>
      <div className="error-state-hint">{hintFor(error)}</div>
      {onRetry && (
        <button className="ghost-button error-state-retry" onClick={onRetry} type="button">
          Try again
        </button>
      )}
    </div>
  );
}
