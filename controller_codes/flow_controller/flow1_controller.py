from controller import Supervisor

TIME_STEP = 32
RIVER_DEF = "River_bed"
SCROLL_SPEED = 0.002

supervisor = Supervisor()
river_node = supervisor.getFromDef(RIVER_DEF)

children_field = river_node.getField('children')
if children_field is None or children_field.getCount() == 0:
    print("Error: No children found in 'River_bed'.")
    exit(1)

river_shape = children_field.getMFNode(0)  # Assuming first child is River Shape
appearance_field = river_shape.getField('appearance')
appearance_node = appearance_field.getSFNode()
texture_transform_field = appearance_node.getField('textureTransform')
texture_transform_node = texture_transform_field.getSFNode()
translation_field = texture_transform_node.getField('translation')

while supervisor.step(TIME_STEP) != -1:
    translation = translation_field.getSFVec2f()
    new_x = (translation[0] + SCROLL_SPEED) % 1.0
    translation_field.setSFVec2f([new_x, translation[1]])
