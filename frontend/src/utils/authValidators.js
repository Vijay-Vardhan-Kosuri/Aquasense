export function validateEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(email || "").trim());
}

export function validatePasswordStrength(password) {
  const p = String(password || "");
  if (p.length < 8) return "Password must be at least 8 characters.";
  return null;
}

export const MIN_PASSWORD_LENGTH = 8;
