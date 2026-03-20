# Lessons Learned

## 2026-03-17: Enrollment UI Bug - Page Refresh on Form Submission

### Issue:
When clicking the "Start Enrollment" button, the UI would "flash" and then reset to the initial state, clearing all inputs.

### Root Cause:
The `start-enroll-btn` was a `type="submit"` button inside an HTML `<form>`. Its `onclick` handler did not call `event.preventDefault()`. This caused the browser to trigger a standard form submission, which refreshed the page, resetting the JavaScript state (`enrollmentMode = false`) and clearing the input fields.

### Solution:
1. Changed the button type to `type="button"` to avoid default form submission.
2. Added `e.preventDefault()` to the `onclick` handler as a second layer of protection.
3. Added basic input validation to prevent entering enrollment mode with empty fields.

### Rule for the future:
Always use `type="button"` for buttons that are handled purely by JavaScript (AJAX/Fetch) or ensure `event.preventDefault()` is called to prevent unwanted page reloads when using `<form>` elements.
