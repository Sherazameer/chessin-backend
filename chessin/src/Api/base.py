# # chessin/src/Api/base.py
# from rest_framework import status
# from rest_framework.response import Response

# class TaggedViewSetMixin:
#     def _tagged(self, payload, status_code=status.HTTP_200_OK):
#         tag, message = self._get_actor_tag()
#         if isinstance(payload, dict):
#             merged = {**payload}
#             merged.setdefault('message', message)
#             merged.setdefault('actor', tag)
#             return Response(merged, status=status_code)
#         return Response(
#             {'actor': tag, 'message': message, 'data': payload},
#             status=status_code,
#         )
    
#     def _get_actor_tag(self):
#         raise NotImplementedError