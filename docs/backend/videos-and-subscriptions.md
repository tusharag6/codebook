---
sidebar_position: 12
---
# Finishing the Video App: Videos & Subscriptions

We have the `Video` and `Subscription` models, but no endpoints for them yet. This chapter adds them.

| Method | Route | Does | Login |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/videos` | Publish a video | Yes |
| `GET` | `/api/v1/videos/:videoId` | Get a video | Yes |
| `POST` | `/api/v1/videos/:videoId/view` | Count a view, add to history | Yes |
| `PATCH` | `/api/v1/videos/:videoId` | Edit title or description | Owner |
| `PATCH` | `/api/v1/videos/:videoId/publish` | Publish / unpublish | Owner |
| `DELETE` | `/api/v1/videos/:videoId` | Delete | Owner |
| `POST` | `/api/v1/subscriptions/:channelId` | Subscribe / unsubscribe | Yes |

---

## 1. An uploader that accepts video

The image uploader from [File Uploads](file-uploads-multer-cloudinary.md) rejects videos on purpose. Make a second one with its own limits.

```javascript
// src/middlewares/videoUpload.middleware.js
import multer from "multer";
import fs from "node:fs";
import { randomUUID } from "node:crypto";
import { ApiError } from "../utils/ApiError.js";

const TEMP_DIR = "./temp";
fs.mkdirSync(TEMP_DIR, { recursive: true });

const ALLOWED = {
  videoFile: { "video/mp4": ".mp4", "video/webm": ".webm" },
  thumbnail: { "image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp" },
};

export const videoUpload = multer({
  storage: multer.diskStorage({
    destination: (req, file, cb) => cb(null, TEMP_DIR),
    filename: (req, file, cb) => cb(null, randomUUID() + ALLOWED[file.fieldname][file.mimetype]),
  }),
  limits: { fileSize: 100 * 1024 * 1024, files: 2 },
  fileFilter: (req, file, cb) => {
    // hasOwn: a mimetype of "toString" must not pass
    if (!Object.hasOwn(ALLOWED, file.fieldname) || !Object.hasOwn(ALLOWED[file.fieldname], file.mimetype)) {
      return cb(new ApiError(415, `Unsupported file for ${file.fieldname}`));
    }
    cb(null, true);
  },
});
```

> [!NOTE]
> The mimetype comes from the client and can be faked. Cloudinary rejects files it can't read as media. For large videos, upload **directly** from the browser to storage using a signed URL, so the file never passes through your server.

---

## 2. The controller

To delete files from Cloudinary later we need their `public_id`, so add two fields to the video schema:

```js
// src/models/video.model.js (inside videoSchema)
videoPublicId: { type: String },
thumbnailPublicId: { type: String },
```

```javascript
// src/controllers/video.controller.js
import { v2 as cloudinary } from "cloudinary";
import { Video } from "../models/video.model.js";
import { User } from "../models/user.model.js";
import { ApiError } from "../utils/ApiError.js";
import { ApiResponse } from "../utils/ApiResponse.js";
import { asyncHandler } from "../utils/asyncHandler.js";
import { uploadOnCloudinary } from "../utils/cloudinary.js";

// Load a video and make sure the logged in user owns it
const findOwnVideo = async (videoId, userId) => {
  const video = await Video.findById(videoId);
  if (!video) throw new ApiError(404, "Video not found");
  if (!video.owner.equals(userId)) throw new ApiError(403, "This is not your video");
  return video;
};

// Delete uploaded files. A failed delete is logged so it can be retried
const removeAssets = async (...assets) => {
  const results = await Promise.allSettled(
    assets
      .filter((asset) => asset?.public_id)
      .map((asset) =>
        cloudinary.uploader.destroy(asset.public_id, { resource_type: asset.resource_type ?? "image" })
      )
  );
  results
    .filter((result) => result.status === "rejected")
    .forEach((result) => console.error("Cloudinary cleanup failed:", result.reason));
};

export const publishVideo = asyncHandler(async (req, res) => {
  const title = req.body?.title;
  const description = req.body?.description;
  const videoPath = req.files?.videoFile?.[0]?.path;
  const thumbnailPath = req.files?.thumbnail?.[0]?.path;

  if (typeof title !== "string" || typeof description !== "string" || !title.trim() || !description.trim()) {
    throw new ApiError(400, "Title and description are required");
  }
  if (!videoPath || !thumbnailPath) {
    throw new ApiError(400, "Video file and thumbnail are required");
  }

  let videoFile, thumbnail, video;
  try {
    videoFile = await uploadOnCloudinary(videoPath);
    // an image renamed to .mp4 uploads fine, but is not a video
    if (videoFile?.resource_type !== "video") throw new ApiError(400, "Video upload failed");

    thumbnail = await uploadOnCloudinary(thumbnailPath);
    if (!thumbnail) throw new ApiError(502, "Thumbnail upload failed");

    video = await Video.create({
      videoFile: videoFile.secure_url,
      videoPublicId: videoFile.public_id,
      thumbnail: thumbnail.secure_url,
      thumbnailPublicId: thumbnail.public_id,
      title,
      description,
      duration: videoFile.duration, // Cloudinary reports this for videos
      owner: req.user._id,
    });
  } catch (error) {
    // don't leave files behind that no record points to
    await removeAssets(videoFile, thumbnail);
    throw error;
  }

  return res.status(201).json(new ApiResponse(201, video, "Video published"));
});

// Unpublished videos are visible only to their owner
const visibleTo = (req) => ({
  _id: req.params.videoId,
  $or: [{ isPublished: true }, { owner: req.user._id }],
});

export const getVideoById = asyncHandler(async (req, res) => {
  // A GET only reads: prefetches and retries must not count as views
  const video = await Video.findOne(visibleTo(req)).populate("owner", "userName fullName avatar");
  if (!video) throw new ApiError(404, "Video not found");

  return res.status(200).json(new ApiResponse(200, video, "Video fetched"));
});

// The player calls this when playback starts
export const recordView = asyncHandler(async (req, res) => {
  const video = await Video.findOneAndUpdate(
    visibleTo(req),
    { $inc: { views: 1 } }, // atomic: no lost counts
    { returnDocument: "after" }
  );
  if (!video) throw new ApiError(404, "Video not found");

  await User.updateOne({ _id: req.user._id }, { $addToSet: { watchHistory: video._id } });

  return res.status(200).json(new ApiResponse(200, { views: video.views }, "View recorded"));
});

export const updateVideo = asyncHandler(async (req, res) => {
  const video = await findOwnVideo(req.params.videoId, req.user._id);
  const { title, description } = req.body ?? {};

  // Copy only the fields a user may change. Never assign req.body wholesale
  if (typeof title === "string") video.title = title;
  if (typeof description === "string") video.description = description;
  await video.save();

  return res.status(200).json(new ApiResponse(200, video, "Video updated"));
});

export const togglePublish = asyncHandler(async (req, res) => {
  const video = await findOwnVideo(req.params.videoId, req.user._id);
  video.isPublished = !video.isPublished;
  await video.save();

  return res
    .status(200)
    .json(new ApiResponse(200, { isPublished: video.isPublished }, "Publish status changed"));
});

export const deleteVideo = asyncHandler(async (req, res) => {
  const video = await findOwnVideo(req.params.videoId, req.user._id);
  await video.deleteOne();

  // The record is gone already; a failed cleanup must not fail the request
  await removeAssets(
    { public_id: video.videoPublicId, resource_type: "video" },
    { public_id: video.thumbnailPublicId }
  );
  await User.updateMany({ watchHistory: video._id }, { $pull: { watchHistory: video._id } });

  return res.status(200).json(new ApiResponse(200, {}, "Video deleted"));
});
```

> [!WARNING]
> Unpublishing only hides the record. Anyone who already has the Cloudinary URL can still play it; truly private video needs authenticated delivery with short-lived signed URLs. The watch history pipeline in [Aggregation](aggregation-and-pagination.md) should also start its video sub-pipeline with `{ $match: { isPublished: true } }`.

---

## 3. Toggle a subscription

```javascript
// src/controllers/subscription.controller.js
import { Subscription } from "../models/subscription.model.js";
import { User } from "../models/user.model.js";
import { ApiError } from "../utils/ApiError.js";
import { ApiResponse } from "../utils/ApiResponse.js";
import { asyncHandler } from "../utils/asyncHandler.js";

export const toggleSubscription = asyncHandler(async (req, res) => {
  const { channelId } = req.params;
  const subscriber = req.user._id;

  if (subscriber.equals(channelId)) {
    throw new ApiError(400, "You cannot subscribe to yourself");
  }
  if (!(await User.exists({ _id: channelId }))) {
    throw new ApiError(404, "Channel not found");
  }

  // Try to unsubscribe first. If nothing was deleted, subscribe
  const removed = await Subscription.findOneAndDelete({ subscriber, channel: channelId });
  if (!removed) {
    await Subscription.create({ subscriber, channel: channelId });
  }

  return res
    .status(200)
    .json(new ApiResponse(200, { subscribed: !removed }, "Subscription updated"));
});
```

The **unique index** on `{ subscriber, channel }` means two fast clicks can't create two subscriptions: the second insert fails with error `11000`, and the error handler returns `409`.

---

## 4. Routes

```javascript
// src/routes/video.routes.js
import { Router } from "express";
import { z } from "zod";
import { verifyJWT } from "../middlewares/auth.middleware.js";
import { validate } from "../middlewares/validate.middleware.js";
import { removeTempFiles } from "../middlewares/multer.middleware.js";
import { videoUpload } from "../middlewares/videoUpload.middleware.js";
import { objectId } from "../validators/common.validator.js";
import {
  publishVideo,
  getVideoById,
  recordView,
  updateVideo,
  togglePublish,
  deleteVideo,
} from "../controllers/video.controller.js";

const router = Router();
router.use(verifyJWT); // every video route needs login, checked before any upload

const validId = validate(z.object({ videoId: objectId }), "params");

router.post(
  "/",
  removeTempFiles,
  videoUpload.fields([
    { name: "videoFile", maxCount: 1 },
    { name: "thumbnail", maxCount: 1 },
  ]),
  publishVideo
);

router
  .route("/:videoId")
  .get(validId, getVideoById)
  .patch(validId, updateVideo)
  .delete(validId, deleteVideo);

router.post("/:videoId/view", validId, recordView);
router.patch("/:videoId/publish", validId, togglePublish);

export default router;
```

```javascript
// src/routes/subscription.routes.js
import { Router } from "express";
import { z } from "zod";
import { verifyJWT } from "../middlewares/auth.middleware.js";
import { validate } from "../middlewares/validate.middleware.js";
import { objectId } from "../validators/common.validator.js";
import { toggleSubscription } from "../controllers/subscription.controller.js";

const router = Router();

router.post(
  "/:channelId",
  verifyJWT,
  validate(z.object({ channelId: objectId }), "params"),
  toggleSubscription
);

export default router;
```

```js
// src/app.js (with the other routes, before errorHandler)
import videoRouter from "./routes/video.routes.js";
import subscriptionRouter from "./routes/subscription.routes.js";

app.use("/api/v1/videos", videoRouter);
app.use("/api/v1/subscriptions", subscriptionRouter);
```

`validate` and `objectId` come from [Request Validation](request-validation.md).
