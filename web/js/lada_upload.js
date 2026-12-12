import { app } from "../../../scripts/app.js";
import { api } from "../../../scripts/api.js";

console.log("[Lada Video Decensor] lada_upload.js loaded");

app.registerExtension({
    name: "Lada.VideoDecensor",
    async beforeRegisterNodeDef(nodeType, nodeData, app) {
        if (nodeData.name === "LadaVideoDecensor") {
            const onNodeCreated = nodeType.prototype.onNodeCreated;
            nodeType.prototype.onNodeCreated = function () {
                const r = onNodeCreated ? onNodeCreated.apply(this, arguments) : undefined;
                
                const videoWidget = this.widgets ? this.widgets.find((w) => w.name === "video_path") : null;
                if (videoWidget) {
                    const fileInput = document.createElement("input");
                    fileInput.type = "file";
                    fileInput.accept = "video/webm,video/mp4,video/x-matroska,image/gif";
                    fileInput.style.display = "none";
                    document.body.append(fileInput);
                    
                    fileInput.onchange = async () => {
                        if (fileInput.files.length) {
                            const file = fileInput.files[0];
                            const body = new FormData();
                            body.append("image", file);
                            
                            const resp = await api.fetchApi("/upload/image", {
                                method: "POST",
                                body,
                            });
                            
                            if (resp.status === 200) {
                                const data = await resp.json();
                                const filename = data.name;
                                if (!videoWidget.options.values.includes(filename)) {
                                    videoWidget.options.values.push(filename);
                                }
                                videoWidget.value = filename;
                                if (videoWidget.callback) {
                                    videoWidget.callback(filename);
                                }
                            } else {
                                alert("Failed to upload video file.");
                            }
                        }
                    };
                    
                    this.addWidget("button", "Choose video to upload", "upload", () => {
                        fileInput.click();
                    });
                }

                return r;
            };
        }
    }
});
