## model: scrfd_500m_bnkps.onnx

### Input

name: **input.1**

tensor: `**float32[?,3,?,?]**`

### Output

name: **score_8**

tensor: `**float32[?,?,1]**`

name: **score_16**

tensor: `**float32[?,?,1]**`

name: **score_32**

tensor: `**float32[?,?,1]**`

name: **bbox_8**

tensor: `**float32[?,?,4]**`

name: **bbox_16**

tensor: `**float32[?,?,4]**`

name: **bbox_32**

tensor: `**float32[?,?,4]**`

name: **kps_8**

tensor: `**float32[?,?,10]**`

name: **kps_16**

tensor: `**float32[?,?,10]**`

name: **kps_32**

tensor: `**float32[?,?,10]**`

---

## model: scrfd_2.5g.onnx

### Input

name: **input.1**

tensor: `**float32[1,3,?,?]**`

### Output

name: **446**

tensor: `**float32[?,1]**`

name: **466**

tensor: `**float32[?,1]**`

name: **486**

tensor: `**float32[?,1]**`

name: **449**

tensor: `**float32[?,4]**`

name: **469**

tensor: `**float32[?,4]**`

name: **489**

tensor: `**float32[?,4]**`

name: **452**

tensor: `**float32[?,10]**`

name: **472**

tensor: `**float32[?,10]**`

name: **492**

tensor: `**float32[?,10]**`

---

## model: MiniFASNetV2.onnx

### Input

name: **input**

tensor: `**float32[batch_size,3,80,80]**`

### Output

name: **output**

tensor: `**float32[batch_size,3]**`

---

## model: w600k_mbf.onnx

### Input

name: **input.1**

tensor: `**float32[None,3,112,112]**`

### Output

name: **516**

tensor: `**float32[1,512]**`
