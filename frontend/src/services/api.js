
const API_BASE_URL = (
  import.meta.env.VITE_API_URL ||
  "http://127.0.0.1:8000"
).trim().replace(/\/+$/, "");

export async function generateTaskPlan(goal) {
  const controller = new AbortController();

  const timeout = setTimeout(() => {
    controller.abort();
  }, 90000);

  try {
    const response = await fetch(
      `${API_BASE_URL}/api/plan`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ goal }),
        signal: controller.signal,
      }
    );

    let data;

    try {
      data = await response.json();
    } catch (error) {
      if (error.name === "AbortError") {
        throw error;
      }

      throw new Error(
        "The server returned an invalid response.",
        { cause: error }
      );
    }

    if (!response.ok) {
      if (Array.isArray(data.detail)) {
        throw new Error(
          data.detail.map((error) => error.msg).join(", ")
        );
      }

      throw new Error(
        typeof data.detail === "string"
          ? data.detail
          : "Failed to generate task plan."
      );
    }

    return data;

  } catch (error) {
    if (error.name === "AbortError") {
      throw new Error(
        "The AI request timed out. Please try again.",
        { cause: error }
      );
    }

    if (error instanceof TypeError) {
      throw new Error(
        "Unable to connect to the backend server.",
        { cause: error }
      );
    }

    throw error;

  } finally {
    clearTimeout(timeout);
  }
}
