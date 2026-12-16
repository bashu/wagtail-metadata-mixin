# Spec Delta

## ADDED Requirements

### Requirement: Wrong base class order is reported
When `wagtailmetadata` is installed, the system checks SHALL report a warning with id `wagtailmetadata.W001` for every installed page model that subclasses both the metadata mixin and Wagtail's `Page` but has `Page` before the mixin in its method resolution order. The warning SHALL name the model and give a hint with the correct order. Page models with the mixin before `Page` SHALL NOT be reported.

#### Scenario: Page listed before the mixin
- **GIVEN** a page model declared as `class MyPage(Page, MetadataPageMixin)`
- **WHEN** the system checks run
- **THEN** there is one `wagtailmetadata.W001` warning for `MyPage`
- **AND** its hint shows `class MyPage(MetadataPageMixin, Page)`

#### Scenario: Mixin listed before Page
- **GIVEN** a page model declared as `class MyPage(MetadataPageMixin, Page)`
- **WHEN** the system checks run
- **THEN** there is no `wagtailmetadata.W001` warning

#### Scenario: Checks still pass
- **GIVEN** a project whose only problem is a page model with the wrong order
- **WHEN** the system checks run
- **THEN** the result is a warning, not an error, so commands that run the checks keep running
