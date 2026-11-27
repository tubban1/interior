"""固定卡座底箱止于后立板正面，侧面拼接缝下保留独立的承托木方。"""
def apply(b):
    depth=b.dims[1]/100
    front=-.455
    previous_back=.485
    new_back=.388
    for obj in b.objects:
        if obj.name.startswith('upholstery.plinth'):
            for point in obj.data.vertices:
                fraction=(point.co.y/depth-front)/(previous_back-front)
                point.co.y=depth*(front+fraction*(new_back-front))
    for side in (-1,1):
        b.box('rear.ledger.block',(side*.42,new_back,.235),(.063,.062,.10),'oiled_ash',.025)
