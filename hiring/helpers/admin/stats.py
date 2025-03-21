from django.db.models import Count, Max
from hiring.models import Employer, Company, Sector

def get_sector_counts(model, sector_field='sector_id'):
    """ Get the count of jobseekers or job postings per sector, along with percentages."""

    sector_counts = model.objects.values(sector_field).annotate(count=Count(sector_field))
    total_counts = sector_counts.aggregate(Max('count'))['count__max']

    for count in sector_counts:
        if count[sector_field] is not None:
            count[sector_field] = Sector.objects.get(pk=count[sector_field])
            count['percentage'] = round((count['count'] / total_counts) * 100) if total_counts else 0
    
    return sector_counts

def get_company_counts():
    """Get the count of employers per company, along with percentages."""
    
    employer_counts = Employer.objects.values('company_name_id').annotate(count=Count('company_name_id'))
    total_counts = employer_counts.aggregate(Max('count'))['count__max']

    for count in employer_counts:
        if count['company_name_id'] is not None:
            count['company_name_id'] = Company.objects.get(pk=count['company_name_id'])
            count['percentage'] = round((count['count'] / total_counts) * 100) if total_counts else 0
    
    return employer_counts