export function validateIngestionFile(file) {
  if (!file) return "Select a file first.";
  const name = file.name.toLowerCase();
  if (!name.endsWith(".csv") && !name.endsWith(".xlsx") && !name.endsWith(".xls")) {
    return "Only .csv and .xlsx files are supported.";
  }
  return null;
}
