from controller import Supervisor

TIME_STEP = 32
RIVER_DEF = "River"
SCROLL_SPEED = 0.002  # Adjust as needed for speed of flow

supervisor = Supervisor()
river_node = supervisor.getFromDef(RIVER_DEF)
if river_node is None:
    print("Error: Node with DEF 'River Shape' not found.")
    exit(1)

# Access the 'appearance' field of River Shape
appearance_field = river_node.getField('appearance')
if appearance_field is None:
    print("Error: 'appearance' field not found in 'River Shape'.")
    exit(1)

appearance_node = appearance_field.getSFNode()
if appearance_node is None:
    print("Error: Appearance node is None.")
    exit(1)

# Access the 'textureTransform' field of the Appearance node
texture_transform_field = appearance_node.getField('textureTransform')
if texture_transform_field is None:
    print("Error: 'textureTransform' field not found.")
    exit(1)

texture_transform_node = texture_transform_field.getSFNode()
if texture_transform_node is None:
    print("Error: TextureTransform node is None.")
    exit(1)

translation_field = texture_transform_node.getField('translation')
if translation_field is None:
    print("Error: 'translation' field not found in textureTransform node.")
    exit(1)

while supervisor.step(TIME_STEP) != -1:
    translation = translation_field.getSFVec2f()
    new_x = (translation[0] + SCROLL_SPEED) % 1.0
    translation_field.setSFVec2f([new_x, translation[1]])
