
const STORAGE_KEY = "ai-task-planner-v1";

export function loadSavedPlan() {
  try {
    const savedData = localStorage.getItem(STORAGE_KEY);

    return savedData ? JSON.parse(savedData) : null;
  } catch {
    return null;
  }
}

export function savePlan(data) {
  try {
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify(data)
    );
  } catch {
    console.warn("Unable to save task plan locally.");
  }
}
