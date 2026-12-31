// Copies the images that notes link to from docs/ into public/, where Next can serve them.
import fs from "node:fs";

fs.rmSync("public/docs", { recursive: true, force: true });
fs.cpSync("docs", "public/docs", {
  recursive: true,
  filter: (file) => fs.statSync(file).isDirectory() || /\.(svg|png|jpe?g|gif|webp)$/i.test(file),
});
