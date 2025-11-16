# Author: Aleksandar Trajković 0071/2022
from dal import autocomplete

from api.models import Kategorija


class CategoryAutocomplete(autocomplete.Select2QuerySetView):
    """
    API call used for suggesting transaction categories

    + **Parameters**:
        + *q* - the category the user has inputted so far
    + **Returns**: A list of all categories starting with *q*, and if there is none, a new category with the name *q*
    + **Author**: Aleksandar Trajković 0071/2022
    """

    def get_queryset(self):
        """
        Method used for filtering categories

        + **Parameters**:
            + *q* - the category the user has inputted so far
        + **Returns**: A list of all categories starting with *q*
        + **Author**: Aleksandar Trajković 0071/2022
        """
        qs = Kategorija.objects.all()
        if self.q:
            qs = qs.filter(naziv__istartswith=self.q)
        return qs

    def get_results(self, context):
        """
        Method used for passing the category options to the user

        + **Parameters**:
            + *q* - the category the user has inputted so far
        + **Returns**: A list of all categories starting with *q*, and if there is none, a new category with the name *q*
        + **Author**: Aleksandar Trajković 0071/2022
        """
        results = super().get_results(context)
        term = self.q

        allowed_new = self.request.GET.get('allowed_new') == 'true'
        if allowed_new and term and not Kategorija.objects.filter(naziv__istartswith=term).exists():
            results = [{
                "id": f"__new__{term}",
                "text": term
            }]
        return results