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

## 2026-03-24: Image Distortion in Frontend Pre-processing

### Issue:
Face recognition similarity scores dropped significantly (below 0.75 threshold) and enrollment failed with "Face not detected" or low detection scores. Preview images looked stretched/squeezed.

### Root Cause:
The `react-webcam` component's `getScreenshot()` by default returns a screenshot at the size of the displayed video element, which might have a different aspect ratio or smaller resolution (e.g., 640x360) than the source video stream (1280x720). The crop logic was assuming a 16:9 source and attempted to crop a 640x640 square from it, but if the source was already smaller in height, it would stretch the 360px height to 640px, causing vertical distortion.

### Solution:
1. Added `forceScreenshotSourceSize={true}` to the `Webcam` component to ensure screenshots are always taken at the source resolution (1280x720).
2. Implemented a robust center-crop logic that calculates the largest possible square from the source (regardless of its dimensions) and then scales it to the target 640x640 size. This prevents any stretching or squashing of the image.

### Rule for the future:
When processing images from a webcam for AI/CV tasks, always enforce the source resolution for screenshots and use robust aspect-ratio-preserving crop/scale logic to prevent distortion. Verify image dimensions at each stage of the pipeline if possible.

## 2026-03-25: Testing Global Exception Handlers with FastAPI TestClient

### Issue:
When testing global exception handlers in FastAPI using `TestClient`, the client may raise the exception directly to the test case instead of returning the JSON response from the handler, causing the test to fail.

### Root Cause:
By default, `TestClient` has `raise_server_exceptions=True`, which re-raises any unhandled exception (or exceptions handled by custom handlers) in the test process. This bypasses the logic where the test can assert on the status code and response body.

### Solution:
Initialize `TestClient` with `raise_server_exceptions=False` when testing custom exception handlers: `client = TestClient(app, raise_server_exceptions=False)`.

### Rule for the future:
Always set `raise_server_exceptions=False` in `TestClient` when writing tests that specifically verify how the application handles exceptions and returns error responses.
